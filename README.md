# Jogo do Blefe 🎭✨

**Jogo do Blefe** é um jogo multiplayer de blefe, criatividade e associação de palavras feito para jogar com amigos diretamente pelo navegador. Com um visual moderno em modo escuro neon (**Noite Neon / Show de Palavras**), o objetivo é inventar definições convincentes para palavras difíceis ou desconhecidas e enganar os outros jogadores!

## 🚀 Como Jogar

1. **Entre na sala:** Todos os jogadores acessam o jogo pelo navegador e escolhem um apelido (nickname).
2. **A Rodada de Blefe:** Uma palavra pouco conhecida (como *perevilho* ou *arcabouço*) é sorteada. Cada jogador deve inventar uma definição falsa (o blefe) que pareça verdadeira.
3. **Votação:** Todas as respostas inventadas aparecem misturadas junto com a definição real. Os jogadores votam naquela que acreditam ser a correta.
4. **Pontuação:**
   - Ganha pontos quem acerta a definição verdadeira.
   - Ganha pontos quem consegue enganar os outros jogadores com o seu blefe.
   - A pontuação fica salva durante a partida ativa: se alguém desconectar e voltar com o mesmo apelido, continua com os mesmos pontos!

## ✨ Funcionalidades

- **Multiplayer em tempo real:** Comunicação instantânea entre os jogadores usando WebSockets (Flask-SocketIO).
- **Reconexão inteligente:** Persistência de pontuação dentro da partida ativa usando o mesmo apelido.
- **Visual Dark Neon:** Interface estilizada com a paleta *Noite Neon / Show de Palavras*.
- **Controle de rodadas:** Fases sincronizadas entre todos os jogadores (criação de blefe, votação e resultado).

## ✍️ Erros propositais

Algumas definições verdadeiras têm pequenos erros de português de propósito. Assim elas se parecem com as respostas escritas pelos jogadores e ficam mais difíceis de identificar.

## 🛠️ Tecnologias Utilizadas

- **Back-end:** Python, Flask e Flask-SocketIO
- **Front-end:** HTML5, CSS3 e JavaScript (`index.html`)

## 📦 Como Rodar Localmente


```bash
git clone https://github.com/arthurpitangajere-ux/jogo_blefe_web.git
cd jogo_blefe_web
pip install -r requirements.txt
python app.py
```

Depois, abra no navegador o endereço que aparecer no terminal.

## 🤖 Uso de IA
Projeto desenvolvido com auxílio de inteligência artificial.
Minha parte: idealização das regras e mecânicas, escolha da identidade visual (Noite Neon / Show de Palavras), testes em grupo, correção de bugs e integração/publicação do código.

Desenvolvido por Arthur Pitanga 🚀
