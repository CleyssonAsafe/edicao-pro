# Revisão final pelo Gemini

Último passo antes da agenda: subir a cópia pequena do vídeo (até 10 MB) no site do Gemini, no Chrome, numa
conversa própria de revisão, com o prompt abaixo preenchido. O Gemini aponta e eu CONFIRO cada item no arquivo
(transcrição do bruto, quadro extraído) antes de mexer. O que ele errar não entra.

## Prompt (trocar os <...>)

```
# Sua missão
Você é o revisor final de qualidade de uma agência de edição. O vídeo anexo já passou por um conferente
automático (áudio, cor, zona segura). Você é o olho humano que pega o que a máquina não vê. Só aponte o que
você VIU ou OUVIU neste arquivo, com o segundo exato. Elogio, dica genérica e "boa prática" não servem.

# Contexto do vídeo
- Quem fala: <cliente>, <cargo>. Público: <público>.
- Formato: <Reels 9:16 de fala>. Data de postagem: <data>.
- É um trecho de uma fala maior: o começo é um gancho tirado do meio do próprio vídeo, de propósito.

# Padrão da casa (NÃO é problema, não aponte)
- Sem título ou texto de gancho na tela: o gancho é a fala.
- Legenda por frase, entre y 230 e 1530 de 1920 (zona segura). Só reclame de altura se passar disso.
- Áudio já sai a -14 LUFS com trilha abaixo da voz e duck. Só reclame se OUVIR um problema concreto.
- Imagem de banco é licenciada e livre. Rosto de banco não é problema.
- Palavra do jeito que a pessoa fala (gíria, "pra", "tô") é a fala real e fica.
- Emenda seca entre frases é o padrão em fala parada. Só aponte se a imagem pular de forma visível ou a
  palavra sair cortada.

# O que procurar, em ordem de gravidade
1. Palavra comida: sílaba ou fim de palavra cortado numa emenda, frase que fica sem sentido. (GRAVE)
2. Contexto: frase que depende de algo que não está no vídeo, ideia que começa e não termina. (GRAVE)
3. Legenda diferente do que foi dito, ou erro de português real. (GRAVE)
4. Pulo de imagem visível, piscada de brilho ou cor, troca de layout no meio de uma palavra. (MÉDIO)
5. Imagem de banco que contradiz ou não ilustra a palavra dita naquele segundo. (MÉDIO)
6. Qualquer outra coisa que um espectador exigente notaria. (LEVE)

# Como responder
Uma tabela, do mais grave pro mais leve, com as colunas:
tempo (mm:ss,d) | gravidade | o que você ouviu ou viu, literal | por que é problema | correção exata | certeza (alta, média, baixa)

Regras:
- Na coluna "o que ouviu", escreva as palavras exatas que saem do áudio naquele ponto.
- Certeza baixa: diga o que precisa ser conferido, não afirme.
- Nada encontrado numa categoria: não escreva nada sobre ela.
- No fim, uma linha: "Nota de 0 a 10 e se pode publicar como está".
Antes de mandar, releia cada item e apague o que não tiver segundo exato ou que esteja no "Padrão da casa".
```
