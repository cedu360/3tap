# Rotina diária do Instagram @3tapbrasil (sessão "Posts diários no Instagram", ambiente IG_TOKEN)

Cinco horários por dia, horário de Brasília. Em cada um: `cd /mnt/project-files/marketing/instagram-auto && node publicar.mjs <turno>`

| Horário | Turno  | O que sai          |
|---------|--------|--------------------|
| 09h37   | manha  | 1 foto + 1 story   |
| 11h47   | reel1  | 1 reel             |
| 14h07   | tarde  | 1 foto + 1 story   |
| 16h47   | reel2  | 1 reel             |
| 19h37   | noite  | 1 foto + 1 story   |

Total por dia: no máximo 3 fotos, 3 stories e 2 reels (o script conta no próprio perfil e para no limite).

Antes de publicar, o script lê o perfil e pula o que repetiria: mesma imagem, legenda parecida com post recente,
ou a mesma profissão nas últimas 24 h (essa só é adiada). `node publicar.mjs <turno> --teste` mostra o que sairia.
A fila.json é só a ordem de preferência; o script pega o próximo item que passa nas verificações.
Se aparecer "nada novo na fila", falta conteúdo: avisar o thread "Instagram e anúncios do CHAMA".
Nunca imprimir, copiar ou gravar o token. Se der erro, não repetir; relatar em uma linha.

## Fila do Muse (14 dias, 07 a 20/12/2026)
- `python3 instagram/muse.py <link-ou-arquivo.json>` lê a fila do Muse, desenha a arte de cada post (`muse-AAAA-MM-DD.jpg`) e põe na `fila.json` com `data` e `turno`. Reimportar troca a versão anterior.
- Item com data só sai naquele dia e turno (18:30 do plano = turno da noite, 10:00 = manhã), na frente da fila normal, e nunca é reaproveitado. Se o dia passar, ele não sai.
- Item com campo entre colchetes ou que o plano manda publicar só com dado real (agenda, caso, procura, números) fica com `"aprovado": false` e `"falta"`. Para liberar: troque a legenda pelo texto real, apague `falta` e mude para `"aprovado": true` antes do dia.
- Os dois reels do plano saem como foto até existir o vídeo real.
