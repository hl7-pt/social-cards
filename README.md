# HL7 Portugal — cartões para redes sociais

Gera as imagens (PNG 1080×1350) dos posts do HL7 Portugal no LinkedIn e no Instagram, sempre com a mesma identidade visual, definida no `design.md` do repositório de operações.

## Como funciona

1. Um pedido `jobs/<slug>.json` entra no ramo `main` (normalmente pelo n8n).
2. A Action [Renderizar cartões](.github/workflows/render.yml) abre o [template](template/card.html) num Chromium sem interface e grava:
   - `out/<slug>.png`: a imagem;
   - `out/<slug>.json`: `{"ok", "errors", "alt", "file"}`.
3. A imagem fica em `https://raw.githubusercontent.com/hl7-pt/social-cards/main/out/<slug>.png`.

Se o pedido falhar (título longo, texto que não cabe, ícone desconhecido), não há PNG e `out/<slug>.json` traz `"ok": false` com os erros.

O template não usa IA nem acede à rede: fonte, ícones e logótipo estão neste repositório. Os campos são sempre texto (nunca HTML) e a ilustração é uma de quatro composições fixas.

## Pedido

```json
{
  "slug": "interop-1min-01",
  "template": "serie",
  "serie": "Interoperabilidade em 1 minuto",
  "numero": 1,
  "titulo": "O que é interoperabilidade?",
  "subtitulo": "Sistemas diferentes a trocar e a compreender a mesma informação.",
  "ilustracao": {
    "tipo": "mosaicos",
    "itens": [
      { "icone": "hospital", "rotulo": "Hospital" },
      { "icone": "pill", "rotulo": "Farmácia" }
    ],
    "centro": "Dados"
  },
  "alt": "Interoperabilidade em 1 minuto, episódio 1: O que é interoperabilidade? Dois mosaicos, hospital e farmácia, ligados por uma seta."
}
```

- `template`: `serie` (anel de 60 traços: cada episódio pinta mais 6 a vermelho e cada 10 episódios fecham o minuto) ou `noticia` (com `categoria` em vez de `serie` e `numero`; círculo cinzento).
- `titulo`: até 2 linhas (de 132 a 84 px). `subtitulo`: até 2 linhas.
- `ilustracao.tipo`:

| Tipo | Campos | Exemplo |
|---|---|---|
| `cadeia` | `blocos` (2–3), `ligacoes` (rótulos das setas), `destaque` (índice, opcional) | [cadeia](examples/exemplo-cadeia.png) |
| `campos` | `cabecalho`, `campos` (2–4: `nome`, `valor`, `destaque`), `nota` | [campos](examples/exemplo-campos.png) |
| `mosaicos` | `itens` (2–4: `icone`, `rotulo`, `destaque`), `centro` (só com 2 ou 3 itens) | [4 itens](examples/exemplo-mosaicos.png), [3 com centro](examples/exemplo-tres.png), [2](examples/exemplo-2.png) |
| `lista` | `linhas` (2–4: `icone`, `texto`), `destaque` (índice) | [lista, notícia](examples/exemplo-lista.png) |

Ícones disponíveis: as chaves de [assets/icons.json](assets/icons.json) (subconjunto do Lucide). Para acrescentar um, copiar o interior do SVG de `lucide-static`.

## Testar localmente

```bash
pip install playwright && python -m playwright install chromium
python3 scripts/render.py examples/exemplo-cadeia.json   # grava em out/
```

## Licenças

- Fonte Source Sans 3: SIL Open Font License ([fonts/OFL.txt](fonts/OFL.txt)).
- Ícones Lucide: ISC ([assets/LUCIDE-LICENSE](assets/LUCIDE-LICENSE)).
- Logótipo do HL7 Portugal: marca da associação; não reutilizar fora dos materiais do HL7 Portugal.
