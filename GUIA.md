# Guia rápido
1. `cp .env.example .env` e preencha as três chaves.
2. `python apofenia.py checar`: precisam aparecer três "OK".
3. `python apofenia.py gerar --extra 4`: não abra `dados/` antes de avaliar.
4. `python apofenia.py avaliar`: três notas por ideia, ex. `4 2 5` (originalidade, utilidade, pertence ao campo?). `sair` pausa; rodar de novo continua.
5. `python apofenia.py julgar`
6. `python apofenia.py analisar`: abra `galeria.html` e `relatorio.md`.

Para uma nova rodada (descarta a atual; guarde antes se quiser): `python apofenia.py gerar --forcar --extra 4`.
