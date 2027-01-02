<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo/postop-logo-dark.svg">
    <img src="docs/logo/postop-logo-light.svg" alt="PostOp" width="360">
  </picture>
</p>

Estúdio do canal **Código da Fé**: cria vídeos verticais que ligam a fé cristã com a tecnologia e posta no TikTok.
Quem apresenta é sempre o mesmo personagem, feito a partir das fotos do dono do canal.

## 14 visuais de graça e um com IA

| <img src="app/static/estudio/capas/papel.webp" alt="Papel" width="150"><br>**Papel** | <img src="app/static/estudio/capas/gibi.webp" alt="Gibi" width="150"><br>**Gibi** | <img src="app/static/estudio/capas/neon.webp" alt="Neon" width="150"><br>**Neon** | <img src="app/static/estudio/capas/vitral.webp" alt="Vitral" width="150"><br>**Vitral** | <img src="app/static/estudio/capas/cordel.webp" alt="Cordel" width="150"><br>**Cordel** |
|:-:|:-:|:-:|:-:|:-:|
| <img src="app/static/estudio/capas/jornal.webp" alt="Jornal" width="150"><br>**Jornal** | <img src="app/static/estudio/capas/giz.webp" alt="Giz na lousa" width="150"><br>**Giz na lousa** | <img src="app/static/estudio/capas/planta.webp" alt="Planta azul" width="150"><br>**Planta azul** | <img src="app/static/estudio/capas/game.webp" alt="Videogame" width="150"><br>**Videogame** | <img src="app/static/estudio/capas/hacker.webp" alt="Hacker" width="150"><br>**Hacker** |
| <img src="app/static/estudio/capas/mosaico.webp" alt="Mosaico" width="150"><br>**Mosaico** | <img src="app/static/estudio/capas/aquarela.webp" alt="Aquarela" width="150"><br>**Aquarela** | <img src="app/static/estudio/capas/cartaz.webp" alt="Cartaz" width="150"><br>**Cartaz** | <img src="app/static/estudio/capas/feltro.webp" alt="Feltro" width="150"><br>**Feltro** | <img src="app/static/estudio/capas/ia.webp" alt="Arte com IA" width="150"><br>**Arte com IA** |

Os 14 primeiros são desenhados por código, com letra, textura, luz e efeitos próprios, e não gastam nada. **Arte com IA**
usa ilustrações (ou vídeos curtos) feitas no OpenRouter como cenário, com o mesmo personagem na frente. O preço aparece
antes de gravar. Os visuais se revezam sozinhos, e você escolhe o peso de cada um no piloto.

## O jeito da animação

- **Abertura que prende**: todo vídeo começa com a pergunta do dia explodindo na tela. São 13 tipos (plantão, dossiê,
  vidro quebrado, túnel, chuva de objetos, cartões, duelo…), e a capa do TikTok sai desse momento.
- **Objeto para todo lado**: 474 objetos e bichos, 105 cenários e 25 efeitos. O que é falado pula na tela como adesivo.
- **Gente de todo formato**: 290 pessoas com corpo, rosto e nariz próprios, em sete formatos (de todo jeito, cabeção,
  palito, tesoura, pixel, teatro de sombras e clássico), e 41 mascotes vivos: celular, robô, nuvem, bug, Bíblia…
- **33 passagens entre cenas**, sorteadas entre as que combinam com o visual, e câmera que passeia e chega perto.
- **Encenação**: 84 poses, 18 expressões, gente que entra andando, cai, gira como cartão ou desce pendurada num fio.

O padrão fica em **Configurações → Gravação**, e cada vídeo pode ter o seu na aba **Visual**.

## Polêmica e atualidade

- **Radar**: uma vez por dia o OpenRouter procura na web o que está em alta entre fé e tecnologia. Só entra assunto com
  fonte lida e data, e o texto só pode afirmar o que está na fonte. Cada busca custa perto de R$ 0,16.
- **Piloto**: três em cada quatro vídeos saem dos temas quentes (dá para mudar). Os outros doze temas completam.
- **54 roteiros prontos**, 20 deles sobre polêmicas e atualidades, com os dois lados e a Bíblia aberta. Eles funcionam
  sem chave nenhuma.

Roteiro novo escrito por IA custa cerca de um centavo de real.

## Quanto gastou e quanto sobrou

Com a chave do OpenRouter no painel, a tela **Custos** mostra o saldo, o gasto de hoje e do mês, a previsão e o que cada
vídeo custou, item por item, já em reais com as taxas. Há um teto por mês (ao chegar nele, nada mais usa IA paga), aviso
de saldo baixo e planilha para baixar. Sem saldo, o piloto continua nos visuais de graça.

O saldo exato da conta só aparece com uma chave de gestão (*management key*), que o OpenRouter separa da chave comum.
Sem ela, você informa quanto colocou e o painel desconta o que foi usado.

## As abas

- **Início**: o que espera você, próximos posts, assuntos em alta, gasto, saldo e a saúde da VM.
- **Criar vídeo**: roteiro pronto, assunto em alta, escrito por IA ou do zero, com prévia no navegador (não usa a VM).
- **Temas e ideias**: catorze frentes de fé e tecnologia, o radar e a sua lista de ideias.
- **Piloto automático**: escolhe o tema e o visual, grava e posta nos seus horários, com ou sem a sua aprovação.
- **Vídeos**: biblioteca, agenda, postagem e custo de cada um.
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
| Tempo | de 2 a 4 minutos numa máquina ARM do GitHub com 1,5 núcleo, conforme o visual. O processador da sua VM pode ser mais lento |
| Tamanho do vídeo | 10 a 45 MB, conforme o visual |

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
Portuguesa Mundial (domínio público). Os 54 roteiros prontos já foram conferidos.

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
   São três máquinas em paralelo; tempo e memória aparecem no resumo da execução.
5. **Liberação**: só se a gravação deu certo, a imagem vira `latest`, `X.Y.Z` e `X.Y`, e sai a release `vX.Y.Z`.

## Por dentro

| Pasta | O que tem |
|---|---|
| `app/static/estudio/motor/` | O motor: o mesmo código desenha a prévia no navegador e o vídeo na VM |
| `app/static/estudio/` | Sons, músicas, letras e capas dos visuais ([licenças](app/static/estudio/LICENCAS.md)) |
| `app/estudio/` | Roteiros, narração, trilha, Bíblia e a gravação (`filma.js`) |
| `app/pipelines/canal.py`, `app/piloto.py` | O caminho de um vídeo e o piloto automático |
| `app/openrouter.py`, `app/ia.py` | OpenRouter: texto, pesquisa na web, imagem e vídeo |
| `app/custos.py`, `app/saldo.py` | A conta em reais, o teto do mês e o saldo |
| `app/publicador.py`, `app/tiktok.py` | Postagem |
| `app/static/js/` | O painel, em JavaScript puro |
| `ferramentas/` | O que gera a Bíblia, os sons e as capas dos visuais. Não roda na VM |
| `app/pipelines/youtube_clips.py` | Gerador antigo de cortes, fora do painel e da imagem |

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
