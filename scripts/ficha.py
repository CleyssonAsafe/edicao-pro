"""Le a ficha visual de um cliente (fichas/<cliente>.json). Sem cliente, vale fichas/_casa.json.
Campo que faltar na ficha do cliente vem da casa.
Fichas de cliente ficam fora do repositorio publico, em ~/.claude/fichas-clientes/edicao/ (repo privado de cada um);
fichas/ do repositorio tem so a casa, o modelo e exemplos."""
import json, os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIVADO = os.path.expanduser('~/.claude/fichas-clientes/edicao')


def carregar(cliente=None):
    casa = json.load(open(os.path.join(RAIZ, 'fichas', '_casa.json'), encoding='utf-8'))
    if not cliente or cliente == '_casa':
        return casa
    p = cliente if cliente.endswith('.json') else os.path.join(RAIZ, 'fichas', cliente + '.json')
    if not os.path.isfile(p):
        p = os.path.join(PRIVADO, cliente + '.json')
    if not os.path.isfile(p):
        raise SystemExit(f'ficha nao existe: {p} (copie fichas/_modelo.json para ~/.claude/fichas-clientes/edicao/)')
    f = json.load(open(p, encoding='utf-8'))
    for k, v in casa.items():
        if isinstance(v, dict):
            f[k] = {**v, **f.get(k, {})}
        else:
            f.setdefault(k, v)
    return f


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def fonte(nome):
    return os.path.join(RAIZ, 'fontes', nome)


def caminho(rel):
    return os.path.join(RAIZ, rel)
