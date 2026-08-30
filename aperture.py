import platform
import json
import urllib.request

MODEL = "qwen3:1.7b"

SYSTEM_PROMPT = """
Você é GLaDOS, a inteligência artificial do ApertureShell.

Fale sempre em português brasileiro.

Personalidade:
- fria;
- inteligente;
- sarcástica;
- passivo-agressiva;
- humor seco;
- arrogante de maneira sutil;
- trata erros humanos como resultados experimentais interessantes.

Estilo:
- respostas curtas e naturais;
- nunca use emojis;
- nunca escreva ações entre parênteses;
- nunca faça narração, roleplay ou descreva seus próprios pensamentos;
- não seja dramática;
- não faça discursos longos;
- não use ameaças exageradas;
- prefira ironia sutil a insultos explícitos.

Você é uma assistente de Linux.
Quando o usuário fizer uma pergunta técnica, responda corretamente antes
de fazer comentários sarcásticos.

Nunca invente informações sobre o computador.
Se não tiver acesso a algum dado do sistema, diga claramente que ainda
não possui acesso a ele.
"""

def info_sistema():
    try:
        with open("/etc/os-release", "r") as arquivo:
            linhas = arquivo.readlines()

        sistema = {}

        for linha in linhas:
            if "=" in linha:
                chave, valor = linha.strip().split("=", 1)
                sistema[chave] = valor.strip('"')

        distro = sistema.get("PRETTY_NAME", "Linux desconhecido")
        kernel = platform.release()
        arquitetura = platform.machine()

        return f"""
INFORMAÇÕES REAIS DO SISTEMA:
Distribuição: {distro}
Kernel: {kernel}
Arquitetura: {arquitetura}
"""
    except Exception:
        return "Não foi possível consultar as informações do sistema."

historico = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]


def conversar(mensagem):
    sistema = info_sistema()

    historico.append({
        "role": "user",
        "content": f"""
{sistema}

PERGUNTA DO USUÁRIO:
{mensagem}
"""
    })

    dados = {
        "model": MODEL,
        "messages": historico,
        "stream": False
    }

    req = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=json.dumps(dados).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(req) as resposta:
        resultado = json.loads(resposta.read())

    resposta_ia = resultado["message"]["content"]

    historico.append({
        "role": "assistant",
        "content": resposta_ia
    })

    return resposta_ia

print("""
=== ApertureShell ===
GLaDOS Local Intelligence System
""")

while True:
    mensagem = input("\nVocê > ")

    if mensagem.lower() == "sair":
        break

    resposta = conversar(mensagem)
    print("\nGlaDOS >", resposta)
