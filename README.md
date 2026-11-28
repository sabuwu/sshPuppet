# sshPuppet

## Estrutura do projeto

```text
.
├── docker/                 # Dockerfile e Compose
├── src/sshpuppet/
│   ├── app.py              # Aplicação FastAPI
│   ├── config.py           # Configurações do host
│   ├── ssh.py              # Integração SSH
│   ├── static/             # JavaScript, CSS e imagens
│   └── templates/          # Páginas HTML
├── .env                    # Configuração local
├── pyproject.toml          # Metadados e dependências
└── uv.lock                 # Versões resolvidas
```

## Executar

```bash
uv run -m sshpuppet
```

O servidor usa `SSH_PUPPET_HOST` e `SSH_PUPPET_PORT` quando definidos no
ambiente; por padrão, escuta em `0.0.0.0:8000`.