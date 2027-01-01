<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo/postop-logo-dark.svg">
    <img src="docs/logo/postop-logo-light.svg" alt="PostOp" width="360">
  </picture>
</p>

Estúdio do canal **Código da Fé**: cria vídeos verticais que ligam a fé cristã com a tecnologia e posta no TikTok.
Quem apresenta é sempre o mesmo personagem, feito a partir das fotos do dono do canal.

## Os quatro visuais

| Visual | Como é feito | Custo de IA por vídeo |
|---|---|---|
| **Papel** (o principal) | Recorte de papel animado, desenhado por código | R$ 0 |
| **Cinema** | Peças 3D com textura de pintura, luz de filme e letra de livro | R$ 0 |
| **Estúdio 3D** | Personagem, elenco, objetos e cenários em 3D, já fotografados | R$ 0 |
| **3D com IA** | Cenários, cenas ou vídeos criados no OpenRouter, com o mesmo personagem | mostrado antes de gravar |

Com um dos 34 roteiros prontos, os três primeiros não gastam nada. Roteiro novo escrito por IA custa cerca de um
centavo de real. A tela **Custos** mostra a previsão de cada visual, o que já foi cobrado, o teto do mês e o dólar com
as taxas. Ao chegar no teto, nada mais usa IA paga.

## O jeito da animação

- **Gente de todo formato**: 290 pessoas com corpo, rosto e nariz próprios (alta, baixa, larga, magra, curvada…), e sete
  formatos para o vídeo inteiro no Papel: de todo jeito, cabeção, palito, tesoura, pixel, teatro de sombras e clássico.
- **41 mascotes vivos**, com rosto, braços e pernas: celular, robô, nuvem, bug, cadeado, Bíblia, candeia, sal, semente…
  Existem no Papel e em 3D.
- **Passagens entre cenas**: 18 no Papel (página, rasgo, recorte em coração, avião de papel, pixels…), 7 no 3D e 4 no
  Cinema. Elas se alternam sozinhas, ou você fixa “página” ou “corte seco”.
- **Câmera viva**: passeia pela cena e chega perto de quem fala. Dá para deixar parada.
- **Encenação**: 84 poses, 18 expressões, gente que entra andando, cai, gira como cartão ou desce pendurada num fio.

O padrão fica em **Configurações → Gravação**, cada vídeo pode ter o seu na aba **Visual**, e o piloto reveza os formatos
que você marcar.

## As abas

- **Início**: o que espera você, próximos posts, gasto do mês e a saúde da VM.
- **Criar vídeo**: roteiro pronto, escrito por IA ou do zero, com prévia no navegador (não usa a VM).
- **Temas e ideias**: doze frentes de fé e tecnologia. O piloto só usa as ligadas.
- **Piloto automático**: escolhe o tema, grava e posta nos seus horários, com ou sem a sua aprovação.
- **Vídeos**: biblioteca, agenda e postagem.
- **Produtos**: o que você vende. Aparece nos vídeos, na legenda e numa página pública de links (`/links`).
- **TikTok**: por onde o vídeo sai, conexão da conta e passo a passo.
- **Seu personagem** e **Acervo**: roupa, rosto, e tudo o que existe para usar nas cenas.
- **Custos**, **Fila** e **Configurações**.

Funciona em celular, tablet e computador. No celular dá para instalar como aplicativo.

## Peso na VM

O desenho é feito por um processo Node que compõe imagens prontas; nada de navegador nem placa de vídeo. A gravação é
de um vídeo por vez, em prioridade baixa e com um núcleo. Medido com vídeos de 40 segundos em 1080x1920, com narração:

| | |
|---|---|
| Memória durante a gravação | até 1,2 GB, só enquanto grava |
| Tempo | numa máquina ARM do GitHub com 1,5 núcleo, perto de 3 minutos em Papel e Estúdio 3D e 4 em Cinema. O processador da sua VM pode ser mais lento |
| Tamanho do vídeo | 10 a 25 MB |

A tela mede o ritmo da sua máquina e passa a prever o tempo real. Em **Configurações** você escolhe 720p, horários em
que a VM não grava e em quantos dias os vídeos já postados são apagados.

## TikTok: o que dá para automatizar

| Caminho | Sai sozinho? | Observação |
|---|---|---|
| Rascunhos do app (API oficial) | Quase: chega uma notificação e você confirma | grátis; até 5 pendentes em 24 h |
| Direto (API oficial) | Sim, mas só como privado até o TikTok auditar o app | a regra diz que ferramenta para a própria conta não é aceita |
| Upload-Post | Sim, em público | serviço pago de terceiros; você contrata e conecta |
| Não postar | Você baixa e sobe na mão | |

O selo de conteúdo gerado por IA vai ligado quando a voz é sintética ou a cena é de IA. Quando o vídeo divulga um
produto seu, o aviso de conteúdo promocional vai junto.

## Bíblia

O texto dos versículos nunca vem da IA: ela só indica a referência, e a plataforma coloca o texto exato da Bíblia
Portuguesa Mundial (domínio público). Os 34 roteiros prontos já foram conferidos.

## Deploy (Portainer / Docker Swarm)

1. Aponte o DNS do domínio (ex.: `postop.seudominio.com`) para o servidor.
2. Portainer → **Stacks → Add stack** → cole `deploy/postop-stack.yml` (usa o Traefik que já existe na rede
   `network_public`) ou `deploy/postop-stack-standalone.yml` (traz o próprio Traefik, para servidor sem proxy).
3. Troque os campos marcados com `<<< TROQUE` e clique em **Deploy the stack**.
4. Acesse o domínio, entre com `ADMIN_USER` / `ADMIN_PASSWORD` e siga os **Primeiros passos** da tela inicial.

**Quem já usa o PostOp**: abra a stack e clique em **Update the stack** com **Re-pull image** ligado. O banco ganha as
tabelas novas sozinho e os vídeos antigos continuam em **Vídeos → Antigos**. Vale copiar da stack nova os limites do
`worker` (2 GB de memória e 1,5 núcleo) e o `API_WORKERS: "1"`.

Se o pacote da imagem no GHCR estiver privado, cadastre o registry `ghcr.io` no Portainer
(usuário do GitHub + token com `read:packages`) ou deixe o pacote público em GitHub → Packages → postop → Settings.

### Variáveis de ambiente

| Variável | Descrição |
|---|---|
| `ADMIN_USER`, `ADMIN_PASSWORD` | Login da plataforma |
| `PUBLIC_URL` | URL pública, sem barra no final (usada no Redirect URI do TikTok) |
| `SECRET_KEY` | Chave da sessão e da criptografia das configurações. Não troque depois de usar |
| `DATABASE_URL` | `postgresql://usuario:senha@host:5432/banco` |
| `DATA_DIR` | Pasta dos vídeos, vozes e modelos (padrão `/data`) |
| `API_WORKERS` | Processos do painel (padrão 1) |

As chaves do OpenRouter, do TikTok e do Upload-Post são coladas no painel e ficam criptografadas no banco.

## CI/CD (GitHub Actions)

A cada push na `main`:

1. **Lint e testes** (ruff + pytest com ffmpeg e o motor de verdade).
2. **Versão**: calcula a próxima versão semver pelos commits desde a última tag
   (`feat:` → minor, `!:`/`BREAKING CHANGE` → major, resto → patch).
3. **Imagem Docker** (amd64 e arm64, ex.: VPS Oracle Ampere) enviada para `ghcr.io/dhqdev/postop` com a tag `sha-…`.
4. **Gravação em ARM**: a imagem sobe numa máquina ARM com os mesmos limites da stack e grava um vídeo em cada visual.
   Tempo e memória aparecem no resumo da execução.
5. **Liberação**: só se a gravação deu certo, a imagem vira `latest`, `X.Y.Z` e `X.Y`, e sai a release `vX.Y.Z`.

## Por dentro

| Pasta | O que tem |
|---|---|
| `app/static/estudio/motor/` | O motor: o mesmo código desenha a prévia no navegador e o vídeo na VM |
| `app/static/estudio/` | Fotos 3D, sons, músicas e letras ([licenças](app/static/estudio/LICENCAS.md)) |
| `app/estudio/` | Roteiros, narração, trilha, Bíblia e a gravação (`filma.js`) |
| `app/pipelines/canal.py`, `app/piloto.py` | O caminho de um vídeo e o piloto automático |
| `app/ia.py`, `app/custos.py` | OpenRouter (imagem e vídeo) e a conta em reais |
| `app/publicador.py`, `app/tiktok.py` | Postagem |
| `app/static/js/` | O painel, em JavaScript puro |
| `atelie3d/` | Scripts do Blender que criaram as peças 3D. Não rodam na VM |
| `app/render2d/`, `app/render3d/`, `app/pipelines/youtube_clips.py`… | Geradores antigos, fora do painel e da imagem |

### Como um roteiro é escrito

Cada cena é uma fala. O que está entre colchetes aparece na tela na hora em que a palavra seguinte é dita:

```text
# escritorio | Provérbios 4:23
[=david@30x1.4.explica; =cadeado@74] Você troca a senha do banco, *mas* e a do coração?
[-cadeado; verso:@Pv 4:23|coração] {Pv 4:23}
```

`=nome` põe em cena, `@30` é a posição na largura, `x1.4` o tamanho, `.explica` a pose e `+feliz` a expressão. `-nome`
tira de cena, `fx confete` solta um efeito, `som sino` toca um som e `passa rasga` escolhe a passagem de entrada da cena. Os botões do editor escrevem isso por você.

## Desenvolvimento

```bash
docker compose up --build        # http://localhost:8000  (admin / admin)
```

Ou sem Docker (precisa de Python 3.12, Node 22 e ffmpeg):

```bash
pip install -r requirements-dev.txt
npm ci --prefix app/estudio
uvicorn app.main:app --reload    # painel
python -m app.worker             # gravação, em outro terminal
pytest -q && ruff check .
```
