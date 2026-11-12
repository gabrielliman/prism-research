# Referências (PDFs)

PDFs dos artigos registrados em `reports/registro/referencias.md` (R1–R18), em `referencias/pdf/`, com o número R no
nome do arquivo. Os PDFs não entram no git (direitos autorais; o `origin` é público): `referencias/fetch.sh` baixa tudo
de novo (arXiv, páginas dos autores ou da conferência) e copia as duas versões locais (`Prism.pdf` OSDI'26 e
`SuperInfer.pdf`, na raiz do checkout principal).

Sem PDF direto:
- **R3 SwapServeLLM**: só a página do Oxford Research Archive (<https://ora.ox.ac.uk/objects/uuid:f15d8679-07b3-467d-b27d-01e112c7b4b1>).
- **R8 GreedyDual-Size** (USITS'97): só em HTML (<https://www.usenix.org/publications/library/proceedings/usits97/full_papers/cao/cao_html/node8.html>).

Ao registrar uma referência nova (R19, ...), acrescente a linha `get` dela em `fetch.sh`.
