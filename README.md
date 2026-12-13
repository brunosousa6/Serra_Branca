# Serra Branca Ar Condicionado: site institucional

Site estático (HTML, CSS e JavaScript puro), sem etapa de build.

## Estrutura

- `index.html`, `servicos/` (4 serviços), `projetos/`, `sobre/`, `contato/` e `404.html`.
- `assets/img/obras/`: 9 fotos reais do portfólio, recortadas para remover a moldura do PDF.
- `assets/img/hvac-*.webp`: 3 imagens ilustrativas geradas digitalmente, sempre com a legenda "Imagem ilustrativa". A home usa `hvac-industrial-hero-v2`; os arquivos anteriores continuam no projeto como reserva (variável `HERO` no gerador).
- `assets/img/og-serra-branca.jpg`: imagem exibida ao compartilhar o link.
- `materiais-originais-gerados/`: arquivos de origem (logo, ilustrações e fotos extraídas do PDF). Não é usado pelo site. `logo-serra-branca-alternativa.svg` é uma versão vetorial em avaliação: só substitua a logo atual com aprovação da empresa.

Os textos, o cabeçalho e o rodapé ficam em `ferramentas/gerar_paginas.py`. Edite esse arquivo e rode `py ferramentas/gerar_paginas.py` (requer `py -m pip install pillow`) para atualizar todas as páginas de uma vez. O HTML gerado é o que vai para a hospedagem. O domínio fica na variável `DOMAIN` do mesmo arquivo.

As obras ficam no dicionário `OBRAS` do gerador (foto, título, tipo e descrição). Para publicar um estudo de caso, preencha `ESTUDOS` e mude `confirmado` para `True` somente depois de a empresa confirmar os dados.

O formulário de `contato/` monta a mensagem no navegador e abre o WhatsApp ou o e-mail. Nenhum dado é armazenado. Os links `?servico=dutos|clima|exaustao|manutencao` já selecionam o serviço.

**Importante:** nunca apresente as imagens ilustrativas como obras executadas.

## Visualizar localmente

Abra um terminal dentro desta pasta e execute:

```bash
py -m http.server 8000
```

Se `py` não estiver disponível, use `python -m http.server 8000`. Para encerrar, pressione `Ctrl+C`.

Acesse `http://localhost:8000`. Não basta abrir `index.html` diretamente em todas as hospedagens: o site usa caminhos absolutos `/assets/...`.

## Publicar

O repositório está ligado ao Cloudflare Workers (projeto `serra-branca`), que publica a branch `main` como arquivos estáticos. Build: nenhum. O arquivo `.assetsignore` impede que os arquivos de apoio (gerador, README, originais) fiquem acessíveis no site.

Publique sempre na raiz do domínio: os caminhos `/assets/...` não funcionam em subpasta.

O domínio configurado nas páginas é `https://serrabrancahvac.com.br`. Depois do registro, adicione-o em **Settings > Domains & Routes** no projeto do Cloudflare. Para trocar o domínio, altere `DOMAIN` em `ferramentas/gerar_paginas.py` e rode o gerador.

Para que endereços inexistentes mostrem a página `404.html`, a configuração do Worker precisa de `not_found_handling = "404-page"`. Confira isso no painel antes de alterar o deploy.

## Checklist antes da divulgação

1. Confirmar o endereço oficial: o PDF lista duas ruas e CEPs. O site mostra apenas Cidade Industrial de Curitiba.
2. Confirmar a área de atendimento e se a empresa elabora PMOC. O site não afirma que elabora.
3. Registrar o domínio, conectar ao Cloudflare e conferir o HTTPS.
4. Adicionar o domínio no Google Search Console e enviar `/sitemap.xml`.
5. Validar a empresa no Perfil da Empresa no Google.
6. Publicar somente avaliações reais, sem inventar depoimentos ou números.
7. Substituir as fotos extraídas do PDF (cerca de 440 px) pelos originais.

Confirmados pela empresa: fundação em 2018, WhatsApp (11) 94855-3404 e instalação de coifas. O e-mail foi transcrito do portfólio.

Não há garantia de indexação nem de posição no Google.
