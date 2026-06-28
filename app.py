import eventlet
eventlet.monkey_patch()

import os
import subprocess
import json
from datetime import datetime
from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import config

app = Flask(__name__)
app.config.from_object('config')
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

HISTORY_FILE = "execution_history.json"

SCRIPTS = {
    "exemploScript": {
        "name": "nome_script1",
        "path": r"./exemploScript.py",
        "requirements": ["Arquivo 1", "Arquivo 2", "Arquivo 3", "Arquivo 4", "Arquivo 5", "Arquivo 6"]
    },
    "exemploScript2": {
        "name": "nome_script2",
        "path": r"./exemploScript.py",
        "requirements": ["Arquivo 1", "Arquivo 2", "Arquivo 3"]
    },
    "exemploScript3": {
        "name": "nome_script3",
        "path": r"./exemploScript.py",
        "requirements": ["Arquivo 1", "Arquivo 2", "Arquivo 3"]
    },
    "exemploScript4": {
        "name": "nome_script4",
        "path": r"./exemploScript.py",
        "requirements": ["Arquivo 1", "Arquivo 2", "Arquivo 3"]
    },
    "exemploScript5": {
        "name": "nome_script5",
        "path": r"./exemploScript.py",
        "requirements": ["Arquivo 1", "Arquivo 2", "Arquivo 3"]
    },
    "exemploScript6": {
        "name": "nome_script6",
        "path": r"./exemploScript.py",
        "requirements": ["Arquivo 1", "Arquivo 2", "Arquivo 3"]
    },
        "exemploScript7": {
        "name": "nome_script7",
        "path": r"./exemploScript.py",
        "requirements": ["Arquivo 1", "Arquivo 2", "Arquivo 3"]
    }
}

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_history(history):
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f)

@app.route('/')
def index():
    history = load_history()
    # Adiciona a última execução aos dados do script para o template inicial
    scripts_with_history = {}
    for sid, sinfo in SCRIPTS.items():
        scripts_with_history[sid] = sinfo.copy()
        scripts_with_history[sid]['last_run'] = history.get(sid, "Nunca executado")
    
    return render_template('index.html', scripts=scripts_with_history)

def run_script(script_id):
    script_info = SCRIPTS.get(script_id)
    if not script_info:
        socketio.emit('output', {'data': f"Erro: Script {script_id} não encontrado.\n"})
        return

    script_path = script_info['path']
    script_name = script_info['name']
    
    socketio.emit('output', {'data': f"\n>>> INICIANDO EXECUÇÃO: {script_name}\n"})
    socketio.emit('output', {'data': f">>> DIRETÓRIO: {os.path.dirname(script_path)}\n"})
    socketio.emit('output', {'data': "--------------------------------------------------\n"})
    
    try:
        process = subprocess.Popen(
            ['python', '-u', script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True,
            cwd=os.path.dirname(script_path)
        )

        while True:
            line = process.stdout.readline()
            if not line and process.poll() is not None:
                break
            if line:
                socketio.emit('output', {'data': line})
                eventlet.sleep(0)

        process.wait()
        
        # Registrar data de execução
        now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        history = load_history()
        history[script_id] = now
        save_history(history)
        
        # Notificar frontend para atualizar a label de tempo
        socketio.emit('update_history', {'script_id': script_id, 'last_run': now})

        socketio.emit('output', {'data': "--------------------------------------------------\n"})
        if process.returncode == 0:
            socketio.emit('output', {'data': f">>> SUCESSO: {script_name} finalizado com êxito.\n"})
        else:
            socketio.emit('output', {'data': f">>> ERRO: {script_name} falhou com código {process.returncode}.\n"})
            
    except Exception as e:
        socketio.emit('output', {'data': f"\n>>> FALHA CRÍTICA NO SERVIDOR: {str(e)}\n"})

@socketio.on('run_script')
def handle_run_script(data):
    script_id = data.get('script_id')
    socketio.start_background_task(run_script, script_id)

if __name__ == '__main__':
    print("Dashboard Verboso com Histórico rodando em http://127.0.0.1:5000")
    debug=True # ativa o auto-reload: o servidor reinicia sozinho ao detectar mudanças no código
    socketio.run(app, debug=True, port=5000)
