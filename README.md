## payment_gateway_simulation

Um pequeno projeto em Python que simula um mini gateway de pagamentos com criação de utilizadores, validação de segurança (PIN e tokens temporários), processamento de pagamentos com verificação de saldo e registo de transações em ficheiro de logs.

### Requisitos
- Python 3.9+
- Sem dependências externas

### Instalação
1. Opcional: criar e ativar um ambiente virtual
```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```
2. Não há dependências externas, mas um `requirements.txt` vazio está incluído para conveniência.

### Estrutura
```
payment_gateway_simulation/
  __init__.py
  models.py
  security.py
  gateway.py
cli.py
logs/
  .gitkeep
README.md
requirements.txt
.gitignore
```

### Funcionalidades
- Criar utilizadores com PIN seguro (hash + salt)
- Depositar fundos
- Processar pagamentos entre utilizadores
- Verificar saldo antes de transações
- Gerar e validar tokens temporários (TTL configurável)
- Registar transações (sucesso/falha) em `logs/transactions.log`

### Utilização Rápida
1. Executar o CLI interativo:
```bash
python cli.py
```
2. Comandos disponíveis:
```
help                           # lista comandos
create_user <name> <pin>       # cria utilizador
deposit <name> <amount>        # deposita fundos
list_users                     # lista utilizadores e saldos
token <name> <pin>             # gera token temporário
pay <sender> <recipient> <amount> <token|pin>
list_tx                        # lista transações
exit                           # sair
```

Exemplos:
```bash
create_user alice 1234
create_user bob 5678
deposit alice 100
token alice 1234               # guarda o token mostrado
pay alice bob 25 <TOKEN_AQUI>  # usa o token gerado
list_users
list_tx
```

Também é possível usar o PIN diretamente em `pay` no lugar do token.

### Notas
- Os dados são mantidos em memória apenas para simulação.
- Os logs são gravados em `logs/transactions.log`.
- Tokens expiram após 5 minutos por omissão.


