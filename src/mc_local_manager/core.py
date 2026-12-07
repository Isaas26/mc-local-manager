"""Configuration and launch checks. No server software is bundled or downloaded."""

from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


CONFIG_NAME = "mclocal.json"


@dataclass(frozen=True)
class Config:
    jar: str
    min_memory_mb: int
    max_memory_mb: int
    java: str = "java"

    @classmethod
    def from_dict(cls, data: dict) -> "Config":
        if not isinstance(data, dict):
            raise ValueError("configuration must be a JSON object")
        expected = {"jar", "min_memory_mb", "max_memory_mb", "java"}
        unknown = set(data) - expected
        if unknown:
            raise ValueError(f"unknown config keys: {', '.join(sorted(unknown))}")
        try:
            config = cls(**data)
        except TypeError as exc:
            raise ValueError(f"invalid configuration: {exc}") from exc
        config.validate()
        return config

    def validate(self) -> None:
        if not isinstance(self.jar, str) or not self.jar or Path(self.jar).suffix.lower() != ".jar":
            raise ValueError("jar must name a .jar file")
        if not isinstance(self.java, str) or not self.java.strip():
            raise ValueError("java must name an executable")
        for name, value in (("min_memory_mb", self.min_memory_mb), ("max_memory_mb", self.max_memory_mb)):
            if type(value) is not int or value < 256:
                raise ValueError(f"{name} must be an integer of at least 256")
        if self.min_memory_mb > self.max_memory_mb:
            raise ValueError("min_memory_mb cannot exceed max_memory_mb")


def initialize(directory: Path, config: Config) -> Path:
    config.validate()
    directory.mkdir(parents=True, exist_ok=True)
    config_path = directory / CONFIG_NAME
    if config_path.exists():
        raise FileExistsError(f"configuration already exists: {config_path}")
    config_path.write_text(json.dumps(config.__dict__, indent=2) + "\n", encoding="utf-8")
    eula_path = directory / "eula.txt"
    if not eula_path.exists():
        eula_path.write_text(
            "# Read https://www.minecraft.net/en-us/eula before changing this value.\n"
            "eula=false\n",
            encoding="utf-8",
        )
    return config_path


def load_config(directory: Path) -> Config:
    path = directory / CONFIG_NAME
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}") from exc
    return Config.from_dict(data)


def _jar_path(directory: Path, jar: str) -> Path:
    path = Path(jar)
    return path if path.is_absolute() else directory / path


def _java_found(java: str) -> bool:
    return bool(shutil.which(java) or Path(java).is_file())


def _eula_accepted(directory: Path) -> bool:
    path = directory / "eula.txt"
    if not path.is_file():
        return False
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip().lower() == "eula=true":
            return True
    return False


def check(directory: Path, config: Config) -> list[str]:
    """Return actionable problems without executing the jar."""
    problems: list[str] = []
    if not _jar_path(directory, config.jar).is_file():
        problems.append(f"server jar not found: {_jar_path(directory, config.jar)}")
    if not _java_found(config.java):
        problems.append(f"Java executable not found: {config.java}")
    if not _eula_accepted(directory):
        problems.append("eula.txt must contain eula=true after you read and accept the Minecraft EULA")
    return problems


def command(directory: Path, config: Config) -> list[str]:
    config.validate()
    return [
        config.java,
        f"-Xms{config.min_memory_mb}M",
        f"-Xmx{config.max_memory_mb}M",
        "-jar",
        str(_jar_path(directory, config.jar).resolve()),
        "nogui",
    ]


def run(directory: Path, config: Config) -> int:
    problems = check(directory, config)
    if problems:
        raise ValueError("\n".join(problems))
    return subprocess.call(command(directory, config), cwd=directory)
