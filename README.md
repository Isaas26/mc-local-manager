# mc-local-manager

Um iniciador local, simples e **não oficial**, para servidores de Minecraft: Java Edition. Ele configura os limites de memória do Java, confere os pré-requisitos e inicia um arquivo `.jar` que você baixou separadamente. Não distribui software, imagens ou marcas da Mojang/Microsoft.

> **Estado:** primeiro protótipo de linha de comando. Ainda não é um painel gráfico, serviço em segundo plano ou hospedagem na nuvem.

## Requisitos

- Python 3.10 ou superior.
- Java compatível com a versão do servidor, acessível pelo comando `java`.
- Um `.jar` do servidor obtido na [página oficial](https://www.minecraft.net/en-us/download/server).

Leia a [EULA oficial](https://www.minecraft.net/en-us/eula). O programa cria `eula.txt` com `eula=false`; **não aceita os termos por você**. Depois de ler e concordar, altere manualmente para `eula=true`.

## Instalação e uso

Na pasta deste projeto:

```bash
python -m pip install -e .
mclocal init ./meu-servidor --jar server.jar --min-mb 1024 --max-mb 2048
```

Coloque o `.jar` baixado em `meu-servidor/server.jar`, leia a EULA e ajuste `meu-servidor/eula.txt` conforme sua decisão. Depois:

```bash
mclocal check ./meu-servidor
mclocal plan ./meu-servidor
mclocal run ./meu-servidor
```

Se `mclocal` não estiver no `PATH` do Windows, use `python -m mc_local_manager.cli` no lugar de `mclocal` em cada comando.

`check` informa o que falta. `plan` mostra o comando que seria executado. `run` abre o servidor no terminal atual; digite `stop` no console do servidor para encerrá-lo com segurança. O programa não abre portas, não altera o firewall e não inicia o servidor automaticamente.

As opções ficam em `mclocal.json`. Você pode editar os limites de memória e o caminho do Java ali. Escolher mais RAM não elimina lag; CPU, disco, versão do Java, mods e rede também influenciam. Evite reservar toda a memória do computador para o servidor.

## Desenvolvimento

```bash
python -m unittest discover -s tests -v
```

Ideias para próximos passos: backups consistentes após desligamento, interface gráfica opcional, perfis de servidores e logs com filtros. Contribuições são bem-vindas; veja [CONTRIBUTING.md](CONTRIBUTING.md). Código sob [licença MIT](LICENSE).

---

**English summary:** An unofficial, dependency-free local launcher for a separately downloaded Minecraft: Java Edition server jar. It checks Java, jar availability and explicit EULA acceptance, then runs the server with configured Java heap limits. It does not bundle Minecraft software or change network settings.
