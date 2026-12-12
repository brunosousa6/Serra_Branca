# Serra Branca Ar Condicionado: site institucional

Site estático (HTML, CSS e JavaScript puro), sem etapa de build.

## Estrutura

- `index.html`, `servicos/` (4 serviços), `projetos/`, `sobre/`, `contato/` e `404.html`.
- `assets/img/obras/`: 9 fotos reais do portfólio, recortadas para remover a moldura do PDF.
- `assets/img/hvac-*.webp`: 3 imagens ilustrativas geradas digitalmente, sempre com a legenda "Imagem ilustrativa".
- `assets/img/og-serra-branca.jpg`: imagem exibida ao compartilhar o link.
- `materiais-originais-gerados/`: arquivos de origem (logo, ilustrações e fotos extraídas do PDF). Não é usado pelo site.

Os textos, o cabeçalho e o rodapé ficam em `ferramentas/gerar_paginas.py`. Edite esse arquivo e rode `py ferramentas/gerar_paginas.py` (requer `py -m pip install pillow`) para atualizar todas as páginas de uma vez. O HTML gerado é o que vai para a hospedagem. O domínio fica na variável `DOMAIN` do mesmo arquivo.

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

Envie o **conteúdo desta pasta** para Cloudflare Pages (upload direto ou GitHub), Netlify ou serviço de hospedagem estática. Build: nenhum. Pasta de saída: raiz `/`. O diretório `materiais-originais-gerados/` é de apoio e pode ser excluído do upload de produção (mas está no pacote para uso posterior).

### Cloudflare Pages via GitHub

1. Em **Workers & Pages**, crie um projeto Pages conectado ao repositório `brunosousa6/Serra_Branca`.
2. Branch de produção: `main`. Framework preset: nenhum.
3. Build command: vazio. Build output directory: `/`.
4. Publique na raiz do domínio: os caminhos `/assets/...` não funcionam em subpasta (por exemplo, GitHub Pages em `/Serra_Branca/`).

O domínio já configurado é `https://serrabrancahvac.com.br`. Depois do primeiro deploy, adicione-o em **Custom domains** no projeto Pages. Para trocar o domínio, altere `DOMAIN` em `ferramentas/gerar_paginas.py` e rode o gerador.

## Checklist antes da divulgação

1. **Confirmar telefone e WhatsApp** com Diego: (11) 94855-3404, conforme portfólio (DDD 11 apesar da sede em Curitiba).
2. **Confirmar e-mail**: diego.serrabrancaar@gmail.com, conforme portfólio.
3. **Confirmar endereço oficial**: PDF lista duas ruas/CEPs; site mostra Curitiba/PR por enquanto.
4. Registrar domínio, publicar e ativar HTTPS.
5. Validar empresa e área de atendimento no Perfil da Empresa no Google.
6. Adicionar domínio no Google Search Console e enviar `/sitemap.xml`.
7. Solicitar e publicar avaliações **reais**, sem inventar depoimentos ou números.
8. Substituir fotografias extraídas do PDF por originais quando puder.
9. Testar desempenho no Lighthouse e conferir em celulares.

O site está otimizado inicialmente para mecanismos de busca, mas **não há garantia de indexação nem de posição no Google**. Os contatos foram transcritos do portfólio, não confirmados independentemente.
