# Dashboard de Orquestração

Dashboard web local para orquestração e monitoramento de scripts Python, com painel de logs em tempo real via WebSocket.

## 📊 Visão Geral

| Funcionalidade | Descrição |
|---|---|
| Acionamento de scripts | Disparo de scripts Python diretamente pela interface |
| Logs em tempo real | Output do processo transmitido linha a linha via WebSocket |
| Histórico de execuções | Registro da última execução de cada script com data e hora |
| Requisitos por script | Tooltip com arquivos necessários antes de acionar cada script |

## Arquitetura

```
Browser (HTML + Socket.IO) ←→ Flask + Flask-SocketIO ←→ subprocess (scripts Python)
```

1. **Frontend** — interface em HTML/CSS puro com Socket.IO client para receber output em tempo real
2. **Backend** — servidor Flask com Flask-SocketIO gerenciando eventos e executando subprocessos
3. **Persistência** — histórico de execuções salvo localmente em `execution_history.json`

## 🛠️ Tecnologias

| Ferramenta | Uso |
|---|---|
| Python | backend e execução dos scripts |
| Flask | servidor web e roteamento |
| Flask-SocketIO | comunicação WebSocket em tempo real |
| Eventlet | servidor assíncrono para suporte ao WebSocket |
| HTML / CSS | interface do dashboard |
| Socket.IO (JS) | client WebSocket no frontend |

## ▶️ Como executar
Crie o arquivo config.py com a secret key para o flask e execute:

```bash
pip install -r requirements.txt
python app.py
```

Acesse `http://127.0.0.1:5000` no navegador.

## ⚙️ Configuração de scripts

Os scripts são registrados diretamente no `app.py` no dicionário `SCRIPTS`:

```python
SCRIPTS = {
    "nomeDoScript": {
        "name": "Nome Exibido no Dashboard",
        "path": r"./caminho/para/script.py",
        "requirements": ["Arquivo necessário 1", "Arquivo necessário 2"]
    }
}
```

## 📁 Estrutura do projeto

```
.
├── app.py                  # servidor Flask + lógica de orquestração
├── config.py               # configurações (não versionado)
├── templates/
│   └── index.html          # interface do dashboard
├── execution_history.json  # histórico de execuções (não versionado)
├── server.out.log          # log de saída do servidor (não versionado)
├── server.err.log          # log de erros do servidor (não versionado)
└── .gitignore
```
