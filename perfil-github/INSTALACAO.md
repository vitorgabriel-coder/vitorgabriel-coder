# Anor Londo

![Anor Londo — um cavaleiro acende as contribuições e enfrenta o Sacristão de Chumbo](./assets/anor-londo.gif)

## Instalação no perfil

1. Extraia o ZIP na raiz do repositório público do perfil, por exemplo `vitorgabriel-coder/vitorgabriel-coder`. Mantenha as pastas `.github`, `scripts` e `assets`. Este pacote preserva o README existente.
2. Cole a linha abaixo no `README.md` e envie os três arquivos e a edição do README para a branch padrão.

```markdown
![Anor Londo — um cavaleiro acende as contribuições e enfrenta o Sacristão de Chumbo](./assets/anor-londo.gif)
```

3. Em **Actions → Anor Londo → Run workflow**, execute uma vez para verificar a atualização. Depois o agendamento diário é às 06h17 UTC (03h17 em Brasília). O GitHub pode atrasar a execução.

O workflow usa o proprietário do repositório e o token automático do Actions. Para consultar outra conta, passe o login depois de `python scripts/anor_londo.py` no YAML. A imagem representa o calendário visível para esse token. O bot precisa de permissão de escrita na branch padrão. Se a branch exigir pull request, a publicação direta pode falhar. A consulta com erro encerra a execução antes de alterar o GIF. Só há commit quando o arquivo muda.

## Execução local opcional

Com Python 3.12 e um token do GitHub já disponível na variável de ambiente `GH_TOKEN` ou `GITHUB_TOKEN`, execute na raiz do projeto.

```powershell
python -m pip install Pillow==12.2.0
python scripts/anor_londo.py vitorgabriel-coder
```

Use `--out previa.gif` para gravar em outro caminho. Mantenha o token fora do código e do Git.

## Leitura da cena

Cada coluna é uma semana, de domingo a sábado de cima para baixo. A passagem do cavaleiro acende os dias ativos da coluna em quatro tons de brasa, seguindo os níveis de contribuição do GitHub. Dias vazios ficam em carvão. As brasas sobem até a lâmina na resposta ao ataque. O balanço do sino e a onda final representam o toque sem áudio.

A prévia incluída reproduz os cinco dias ativos do calendário público de vitorgabriel-coder consultado em dezembro de 2026. O script consulta a API GraphQL em cada execução. A ideia de animar o calendário diariamente veio de [Platane/snk](https://github.com/Platane/snk). O desenho dos personagens, o cenário e a animação são gerados em Python, sem imagens externas.
