# Site Abracaixilhos — Serralharia Civil, Lda

Site estático (HTML + CSS + JS, sem frameworks), preparado para o **GitHub Pages**.
O formulário de orçamento é enviado através do **FormSubmit** (gratuito), que reencaminha
cada pedido — com a fotografia em anexo — para `geral@abracaixilhos.com`.

## Estrutura

```
index.html, servicos.html, empresa.html, galeria.html, contactos.html,
privacidade.html, obrigado.html, 404.html     → páginas do site
assets/css, assets/js, assets/fonts, assets/img → estilos, código, letra e imagens otimizadas
empresa/, servicos/, montagem-de-pvc/, …       → reencaminham os endereços do site antigo (WordPress)
_config.yml                                      → o que o GitHub Pages NÃO deve publicar
_dev/build.py                                    → gera as páginas (textos, serviços, galeria, contactos)
_dev/crops.py                                    → enquadramentos das fotos nos carrosséis
_arquivo-php/                                    → versão PHP antiga do formulário (não usada)
aluminio/, pvc/, portas/, …                      → fotos originais (não são publicadas)
```

## Publicar no GitHub Pages

1. Criar um repositório no GitHub e enviar **toda esta pasta**
   (as pastas de fotos originais e `_dev` não aparecem no site — ver `_config.yml`).
2. No repositório: **Settings → Pages → Build and deployment**
   - *Source*: **Deploy from a branch**
   - *Branch*: `main` · pasta `/ (root)` → **Save**
3. **Domínio próprio (abracaixilhos.com)** — em *Settings → Pages → Custom domain* escrever
   `abracaixilhos.com` e ativar **Enforce HTTPS**. No fornecedor do domínio, apontar o DNS para o GitHub:
   - registos **A** de `abracaixilhos.com` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - registo **CNAME** de `www` → `<utilizador>.github.io`
   - ⚠️ **Não altere os registos MX** (são os do email `geral@abracaixilhos.com`).
4. Sem domínio próprio (ex.: `https://<utilizador>.github.io/<repositorio>/`): em `_dev/build.py`
   mudar `BASE_PATH = "/<repositorio>/"` e voltar a gerar as páginas (só afeta a página 404).

## Ativar o formulário (uma única vez)

1. Depois de publicar, fazer um pedido de teste no site.
2. O FormSubmit envia um email de **ativação** para `geral@abracaixilhos.com` → clicar em **Activate Form**.
3. A partir daí, todos os pedidos chegam a esse email (verifique também a pasta de spam no início).

Opcional: na mensagem de ativação, o FormSubmit indica um endereço "aleatório" que pode substituir o email
em `_dev/build.py` (`CO["form_endpoint"]`), para que o email não fique visível no código da página.

## Alterar textos, fotos ou contactos

Tudo está em `_dev/build.py`. Depois de editar:

```bash
python3 _dev/build.py
```

Para ajustar o enquadramento de uma foto num carrossel, edite a caixa em `_dev/crops.py` e corra
`python3 _dev/crops.py` e depois `python3 _dev/build.py`.

## Testar localmente

```bash
python3 -m http.server 8000
# abrir http://localhost:8000
```

## Segurança

- Política de segurança de conteúdos (CSP) restritiva: sem scripts nem estilos externos ou inline;
  o formulário só pode ser enviado para o próprio site ou para o FormSubmit
- Letra (Montserrat) alojada no próprio site — sem pedidos à Google (RGPD)
- Mapa do Google só carrega com autorização do visitante
- Formulário: validação no site, armadilha anti-bot (`_honey`), fotografia limitada a JPG/PNG/WEBP até 5 MB
- O GitHub Pages serve tudo por HTTPS; o `.htaccess` só é usado se o site passar para um servidor Apache
