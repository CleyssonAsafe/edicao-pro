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


def _achar(rel, *pastas):
    # caminho da ficha: relativo (portatil) ou absoluto antigo; procura na skill e na pasta privada das fichas
    rel = os.path.expanduser(rel)
    for p in pastas:
        f = os.path.join(p, rel)
        if os.path.exists(f):
            return f
    return os.path.join(pastas[0], rel)


def fonte(nome):
    return _achar(os.path.basename(nome) if not os.path.exists(os.path.expanduser(nome)) else nome,
                  os.path.join(RAIZ, 'fontes'), os.path.join(PRIVADO, 'fontes'))


def caminho(rel):
    return _achar(rel, RAIZ, PRIVADO)
