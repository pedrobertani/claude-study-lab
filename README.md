# Claude Study Lab

Projeto pessoal de estudos para **Claude Certified Developer — Foundations (CCDV-F)** e **Claude Certified Architect — Foundations (CCAR-F)**.

**Site:** https://claude-study-lab.pages.dev/

## O que tem

- Duas trilhas separadas, com **150 perguntas cada** — 300 no total.
- Interface, perguntas, alternativas e explicações em **PT — Português**, **EN — English** e **ES — Español**.
- No modo PT, perguntas, alternativas e explicações aparecem em português + inglês; no ES, espanhol + inglês; no EN, somente inglês.
- Idioma mantido ao navegar entre páginas. O idioma não altera respostas, progresso ou gabarito.
- Estudo com feedback imediato, sem limite de tempo, e exame com correção final.
- Tempo total, tempo acumulado em cada pergunta, média e relatório final.
- Filtro por assunto, revisão dos erros, marcação de perguntas, XP, medalhas e tema escuro.
- Exportação de HTML offline, perguntas JSON, modelo preenchido, schema e resultados.
- Importação local de novas perguntas e compartilhamento do HTML com banco atualizado.

O progresso e as perguntas importadas ficam no navegador, separados por certificação. Não há contas, API de IA, chamadas pagas ou banco de dados remoto. O site sorteia perguntas de um banco mantido no projeto.

## Executar

Para **usar o simulado**, não precisa instalar nada: no site, baixe o HTML da trilha e abra no navegador. O pacote ZIP reúne as duas trilhas para navegação offline.

Para **alterar o código e gerar o site**, use Python 3.12 ou superior:

```sh
python3 build.py
```

Abra `dist/index.html` diretamente no navegador. Se preferir um servidor local:

```sh
python3 -m http.server 8000 --directory dist
```

Acesse http://localhost:8000/. O build usa apenas a biblioteca padrão do Python. Não é necessário npm install.

Para executar as verificações de comportamento, use Node.js 18 ou superior:

```sh
python3 build.py
node verify.cjs
```

## Cronômetros

| Medição | Estudo | Exame |
| --- | --- | --- |
| Relógio geral | Soma o tempo com o simulado aberto e visível; sem limite | Mostra tempo decorrido e contagem regressiva do prazo |
| Fora do simulado, aba oculta ou página fechada | Pausa a medição | O prazo geral continua; não pausa a prova |
| Por pergunta | Soma todas as visitas visíveis à pergunta | Soma todas as visitas visíveis à pergunta |
| Leitura da explicação | Conta no tempo da pergunta e no total de estudo | Disponível após entregar, sem alterar tempos finais |
| Voltar à mesma pergunta | Retoma a soma anterior | Retoma a soma anterior |
| Entregar | Congela tempos e salva resultado | Congela tempos; prazo vencido entrega automaticamente |

O resultado mostra duração total, média por pergunta visitada e lista dos tempos individuais. O tempo total do exame pode ser maior que a soma dos tempos por pergunta, pois inclui ausências. O tempo de cada pergunta não tem um limite próprio.

Tempos são salvos em intervalos de cinco segundos e ao navegar, ocultar a aba ou sair normalmente. Uma interrupção abrupta pode perder alguns segundos ainda não salvos. Sessões iniciadas antes desta versão preservam respostas; as medições por pergunta começam com a atualização, identificadas como parciais. Perguntas não visitadas aparecem como “Não medido”.

## Qual arquivo baixar

| Opção | Conteúdo | Para que usar |
| --- | --- | --- |
| Simulado HTML | Aplicação completa da trilha com banco atual e três idiomas | Abrir offline ou enviar um simulado pronto aos colegas |
| Perguntas JSON | Perguntas, opções, respostas corretas, explicações e traduções | Revisar o conteúdo, importar em outro navegador ou usar em outro app |
| Modelo para editar | Dois exemplos preenchidos: resposta única e múltipla | Criar perguntas no formato correto |
| Schema JSON | Descrição dos campos e tipos aceitos | Apoiar integrações e validação por código |
| Meus resultados | Histórico, acertos, duração e tempo por pergunta | Acompanhar evolução; não é um banco importável de perguntas |
| Pacote ZIP | Página inicial e ambas as trilhas, com arquivos de apoio | Navegar entre as duas certificações sem internet |

O HTML exportado inclui perguntas importadas, mas **não inclui seu histórico ou respostas pessoais**. Links de documentação exigem conexão. O armazenamento local ao abrir arquivos depende das permissões e do comportamento do navegador.

## Criar e importar perguntas

1. Abra a certificação certa e baixe o modelo preenchido.
2. Edite perguntas, quatro alternativas e explicações nos campos `pt`, `en` e `es`.
3. Use um ID novo por pergunta; conserve `certification` e selecione um domínio válido.
4. Em `correct`, informe os IDs de uma, duas ou três alternativas corretas. Os IDs precisam existir em `options`.
5. Importe o JSON e confira a mensagem informando quantas perguntas foram adicionadas.
6. Compartilhe o JSON ou baixe um HTML atualizado para enviar o simulado completo.

A importação não publica perguntas no site nem atualiza outros usuários. IDs existentes são ignorados; não são sobrescritos. Para importar uma correção, dê um ID novo à pergunta. IDs duplicados dentro do mesmo arquivo são rejeitados.

**Limites:** 3 MB e 2.000 perguntas por arquivo. O importador verifica certificação, domínio, idiomas, alternativas e gabarito. Arquivos antigos com apenas PT e EN ainda são aceitos; suas perguntas aparecem em inglês ao selecionar ES. Não inclua dados pessoais ou internos.

Exemplo abreviado de envelope:

```json
{
  "format": "claude-study-lab-bank",
  "version": 2,
  "certification": "CCDV-F",
  "questions": []
}
```

Preencha `questions` seguindo o modelo disponível no site; um arquivo vazio não é aceito. Cada texto possui campos de idioma, por exemplo `{"pt":"Texto", "en":"Text", "es":"Texto"}`. A ordem e os IDs das alternativas permanecem iguais entre idiomas; o embaralhamento ocorre somente na apresentação.

## Organização do código

| Arquivo | Responsabilidade |
| --- | --- |
| `app.js` | Simulados, cronômetros, histórico, revisão, importação e exportação |
| `i18n.js` | Idioma da interface e preferência compartilhada |
| `ui-translations.txt` | Texto da interface: uma linha `PT\|EN\|ES` por mensagem |
| `style.css` | Estilos responsivos |
| `questions/ccdv-f.json` | 150 perguntas Developer nos três idiomas |
| `questions/ccar-f.json` | 150 perguntas Architect nos três idiomas |
| `build.py` | Montagem do site estático e arquivos offline |
| `verify.cjs` | Verificações de idiomas, seleção, tempos, persistência e importação |
| `dist/` | Saída gerada, pronta para hospedar |

Edite os bancos em `questions/`; alterações diretamente em `dist/` serão substituídas no próximo build. Não adicione `|` em uma mensagem de `ui-translations.txt`, pois esse caractere separa os idiomas.

## Publicar

A hospedagem principal é um projeto **Cloudflare Pages separado**, chamado `claude-study-lab`, conectado a `pedrobertani/claude-study-lab`. Não usa domínio, configurações ou recursos do SUN7CRM.

- Produção: branch `main`.
- Build e verificação: `python3 build.py && node verify.cjs`.
- Saída: pasta `dist`.
- Imagem de build: versão 3, Python 3.12 e Node.js 22.
- Preview automático de outras branches: desativado.
- Instalação de dependências: dispensada; o projeto não precisa de pacotes npm ou Python.

Ao atualizar a `main`, a Cloudflare busca o novo commit, gera o site, executa as verificações e publica se tudo passar. Se os testes ou o build falharem, a versão anterior permanece publicada. O estado do deploy fica no painel do projeto na Cloudflare. A referência declarativa dos ajustes está em `deploy/cloudflare-pages.json`; as configurações efetivas são mantidas no projeto da Cloudflare.

Para outra hospedagem estática, execute `python3 build.py` e publique `dist/`.

A cópia anterior no ChatGPT Sites continua disponível, mas os commits no GitHub publicam automaticamente **somente na Cloudflare Pages**.

## Conteúdo e guias

| Trilha | Formato de treino completo | Referência usada |
| --- | --- | --- |
| CCDV-F | 70 perguntas, 120 minutos, oito domínios | Guia v1.1, vigente desde 07/12/2026 |
| CCAR-F | 60 perguntas, 120 minutos, cinco domínios | Guia v1.1, novembro/2026 |

- [Guia CCDV-F](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946771/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf)
- [Guia CCAR-F](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946250/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf)
- [Claude Code](https://code.claude.com/docs/en/overview)
- [Claude API](https://platform.claude.com/docs/en/intro)
- [MCP](https://modelcontextprotocol.io/)

A distribuição por domínio usa arredondamento por maiores restos. Os filtros por assunto e erros podem produzir menos perguntas e não seguem os pesos gerais. O laboratório não reproduz a seleção de quatro cenários da CCAR-F. Na CCDV-F, todos os itens do treino contam, embora o exame inclua itens sem pontuação. Percentual de acerto e XP não são conversões da escala da certificação.
