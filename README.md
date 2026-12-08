# Editor rápido de fotos

Ferramenta para colocar um ou mais textos em várias fotos.

## Como usar

1. Instale Python 3 no Windows.
2. Abra o terminal nesta pasta e execute `pip install pillow`.
3. Execute `python editor_fotos.py`.
4. Clique em **Selecionar pasta**.
5. Digite o texto e pressione **Enter** para adicioná-lo à foto.
6. Clique ou arraste para posicionar o último texto adicionado. Repita para adicionar outros textos.
7. Para remover o último texto adicionado, use **Desfazer último texto** ou **Ctrl+Z**. Repita para remover os anteriores da foto atual.
8. Use **Salvar e próxima** ou **Ctrl+Enter** para gravar a imagem na subpasta `editadas` e avançar.

Os botões de salvar, desfazer e refazer ficam no rodapé. Salvar e desfazer são habilitados quando há textos na foto; refazer é habilitado quando há textos desfeitos. Digitar um texto sem pressionar Enter ainda não o adiciona à imagem; salvar considera apenas os textos já adicionados.

Use **Refazer texto** ou **Ctrl+Y** para recuperar os textos removidos pelo Ctrl+Z, com a mesma posição, cor e tamanho. É possível desfazer e refazer várias vezes. Adicionar um novo texto limpa a lista de textos que poderiam ser refeitos. O histórico é reiniciado ao trocar de foto.

Se a gravação falhar, o editor permanece na mesma foto e mantém os textos para tentar novamente. Na última foto, salva e informa a conclusão.

## Atalhos de texto

- `12d` → `12打`
- `5c` → `5盒`
- `10 d` → `10打`
- `3 c` → `3盒`

## Posição

- Clique diretamente na foto para posicionar o último texto adicionado.
- Arraste o mouse para movê-lo.
- O ponto clicado representa o centro do texto.
- **Centralizar texto** coloca o texto selecionado no centro da foto.

## Atalhos

| Tecla | Ação |
| --- | --- |
| Enter, inclusive do teclado numérico | Adicionar texto |
| Ctrl+Enter, inclusive do teclado numérico | Salvar e próxima |
| Ctrl+S | Salvar e próxima |
| Ctrl+Z | Remover o último texto adicionado à foto atual |
| Ctrl+Y | Restaurar o último texto desfeito na foto atual |
| ← | Foto anterior |
| → | Próxima foto sem salvar |

As fotos originais não são alteradas. Os textos são reiniciados ao trocar de foto; este editor ainda não restaura anotações ao voltar a uma foto. Desfazer atua nos textos da foto atual e não reverte arquivos já salvos.

## Testes

Execute `python -m unittest -v test_editor_fotos.py`. Os testes de lógica, gravação e registro dos atalhos não exigem interface gráfica. A aparência e os eventos de teclado reais devem ser conferidos no Windows.
