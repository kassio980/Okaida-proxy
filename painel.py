from flask import Flask, render_template_string, request, jsonify
import subprocess, os

app = Flask(__name__)
USUARIO = os.getenv("PAINEL_USUARIO", "okaida")
SENHA = os.getenv("PAINEL_SENHA", "okaida2026")
CHAVE = os.getenv("CHAVE_MESTRA")

TELA_LOGIN = """
<!DOCTYPE html><html><head><meta charset=utf-8><meta name=viewport content=width=device-width,initial-scale=1>
<title>🔰 PROXY OKAIDA</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#050512;color:#fff;font-family:sans-serif;padding:20px;max-width:420px;margin:50px auto}
.caixa{background:#11122b;padding:25px;border-radius:14px;border:1px solid #30336b}
h1{color:#a29bfe;text-align:center;margin-bottom:20px}
input{width:100%;padding:12px;margin:8px 0;border-radius:8px;border:none;background:#1a1c3a;color:#fff}
button{width:100%;padding:14px;border-radius:8px;border:none;background:#9b59b6;color:#fff;font-weight:bold}
</style></head><body>
<div class=caixa>
<h1>🔐 ACESSO EXCLUSIVO</h1>
<form method=post>
<input name=usuario placeholder=Usuário value=okaida>
<input name=senha type=password placeholder=Senha>
<button>ENTRAR NO SISTEMA</button>
</form></div></body></html>
"""

PAINEL = """
<!DOCTYPE html><html><head><meta charset=utf-8><meta name=viewport content=width=device-width,initial-scale=1>
<title>🔰 PROXY OKAIDA • BASE HARNESS</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#050512;color:#fff;font-family:sans-serif;padding:15px;max-width:700px;margin:0 auto}
.card{background:#11122b;padding:20px;border-radius:12px;margin-bottom:15px;border:1px solid #30336b}
h2{color:#a29bfe;margin-bottom:10px}
button{width:100%;padding:12px;margin:5px 0;border-radius:8px;border:none;font-weight:bold}
.verde{background:#27ae60}.vermelho{background:#c0392b}.azul{background:#2980b9}.roxo{background:#8e44ad}
input{width:100%;padding:10px;margin:5px 0;border-radius:8px;border:none;background:#1a1c3a;color:#fff}
</style></head><body>
<h1 style=text-align:center;color:#a29bfe;margin-bottom:15px>🔰 SISTEMA OKAIDA</h1>
<div class=card><h3>🔑 DADOS</h3><p>Chave: {{chave}}</p><p>Proxy: 127.0.0.1:8000</p></div>
<div class=card><h3>📡 DEPURAÇÃO & FF</h3>
<input id=ipadb value={{ip}} placeholder=IP do celular>
<input id=portaadb value={{porta}} placeholder=Porta ADB>
<button class=verde onclick=conectar()>🔌 CONECTAR</button>
<button class=azul onclick=abrirff()>🎮 ABRIR FF</button>
<button class=roxo onclick=janela()>🪟 JANELA</button>
</div>
<div class=card><h3>⚙️ CONTROLE PROXY</h3>
<button class=verde onclick=lproxy()>INICIAR</button>
<button class=vermelho onclick=pproxy()>PARAR</button>
<button class=azul onclick=status()>STATUS</button>
</div>
<div id=res style=margin-top:10px;padding:10px;border-radius:8px;background:#1a1c3a></div>
<script>
const res = document.querySelector("#res")
async function conectar(){res.innerText="🔌 Conectando...";let r=await fetch("/api/conectar",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({ip:ipadb.value,porta:portaadb.value})});res.innerText=await r.text()}
async function abrirff(){await fetch("/api/abrirff",{method:"POST"});res.innerText="✅ Comando enviado"}
async function janela(){await fetch("/api/janela",{method:"POST"});res.innerText="✅ Permita sobrepor apps"}
async function lproxy(){await fetch("/api/iniciar",{method:"POST"});res.innerText="✅ Iniciado"}
async function pproxy(){await fetch("/api/parar",{method:"POST"});res.innerText="🛑 Parado"}
async function status(){let r=await fetch("/api/status");res.innerText=await r.text()}
</script></body></html>
"""

@app.route("/", methods=["GET","POST"])
def inicio():
    if request.method == "POST" and request.form.get("usuario") == USUARIO and request.form.get("senha") == SENHA:
        return render_template_string(PAINEL, chave=CHAVE, ip=os.getenv("ADB_IP"), porta=os.getenv("ADB_PORTA"))
    return TELA_LOGIN if request.method == "GET" else "<div style=color:red;text-align:center>❌ ACESSO NEGADO</div>"+TELA_LOGIN

@app.route("/api/conectar", methods=["POST"])
def api_conectar():
    d = request.json
    r = subprocess.run(["adb","connect",f"{d['ip']}:{d['porta']}"], capture_output=True, text=True)
    return r.stdout + r.stderr
@app.route("/api/abrirff", methods=["POST"])
def api_ff(): subprocess.Popen(["adb","shell","monkey","-p",os.getenv("FF_PACOTE"),"-c","android.intent.category.LAUNCHER","1"]); return "OK"
@app.route("/api/janela", methods=["POST"])
def api_j(): subprocess.Popen(["adb","shell","am","start","-a","android.intent.action.VIEW","-d","http://127.0.0.1:5000"]); return "OK"
@app.route("/api/iniciar", methods=["POST"])
def api_i(): subprocess.Popen(["redis-server","--daemonize","yes"]); subprocess.Popen(["go","run","./cmd/proxy"]); return "Proxy iniciado"
@app.route("/api/parar", methods=["POST"])
def api_p(): subprocess.run(["pkill","-f","go run ./cmd/proxy"]); subprocess.run(["pkill","redis-server"]); return "Parado"
@app.route("/api/status")
def api_s(): return f"Proxy: {'ATIVO' if subprocess.run(['pgrep','-f','go run ./cmd/proxy']).returncode==0 else 'PARADO'} | Redis: {'ATIVO' if subprocess.run(['pgrep','redis-server']).returncode==0 else 'PARADO'} | ADB: {'CONECTADO' if 'device' in subprocess.run(['adb','devices'],capture_output=True,text=True).stdout else 'DESCONECTADO'}"

if __name__ == "__main__": app.run(host="0.0.0.0", port=5000)
