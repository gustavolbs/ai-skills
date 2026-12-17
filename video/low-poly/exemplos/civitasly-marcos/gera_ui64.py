# embute os prints (o navegador nao deixa ler PNG solto). Rode uma vez antes de abrir filme.html
import base64,json
open('ui64.js','w').write('window.UI64='+json.dumps({n:'data:image/png;base64,'+base64.b64encode(open(f'ui/{n}.png','rb').read()).decode() for n in 'ABCDE'}))
