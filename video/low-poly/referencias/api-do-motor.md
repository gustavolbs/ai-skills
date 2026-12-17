# API do motor (`motor/mundo.js`)

`filme.js` define `function monta(M)` e devolve tomadas em ordem. Unidade: metro. O boneco tem 1,75 m e olha para +z.

```js
function monta(M){const{T,Forma,pessoa,cena,placa,atua,anda,SENTADO,tr,suave,pop,onda}=M;
 const q=(b,w)=>FALA[b].pal.find(x=>x[0].toLowerCase().replace(/[^a-zà-ú]/g,'')==w)[1], ib=b=>FALA[b].ini;
 const s=cena({ceu:['#3f8a6b','#1d4233'],area:3}), ana=pessoa({mulher:1,corte:'coque',camisa:'#c24a32'});
 s.add(ana,new Forma(0).chao(8,8,'#5c9a78').malha());
 return[{cena:s, ini:0,
   cam:(t,d)=>({p:tr(t,[[0,[1,1.6,4]],[2,[0,1.5,3]]]), a:[0,1.1,0], f:36}),
   anima(t,d,g){ana.pose(atua(t,[[0,{}],[1,{brE:1.2,coE:1.4,boca:1}]]),g)}}]}
```

## Tomada
- `ini`: quando começa, em segundos do filme. A primeira é 0. A duração vem da próxima.
- `cam(t,d)`: `p` posição, `a` alvo, `f` lente, `r` inclinação. `t` conta do início da tomada.
- `anima(t,d,g)`: `g` é o tempo geral; passe-o a `pose` para respirar e piscar sem pulo entre cortes.
- `sobre(ctx,t,d)`: desenho 2D por cima (contador grande). `ly`: altura da legenda.
- Cena compartilhada por várias tomadas guarda o estado da última: em cada uma, defina de novo o que aparece e o que some.

## Formas
`new Forma(ao)` junta tudo em uma malha só, com variação de tom por face. `ao` escurece perto do chão.
- `.caixa(l,a,p,cor,{x,y,z,rx,ry,rz,ch,v})`: caixa chanfrada. `ch` é o chanfro.
- `.anel([[y,rx,rz,cx,cz],...],lados,cor,o)`: anéis empilhados. Serve para corpo, coluna, árvore, avião.
- `.esfera(r,cor,o)`, `.chao(l,p,cor,o)`, `.tri(a,b,c,cor)`, `.quad(a,b,c,d,cor)`.
- `.malha({luz:1})` para coisa que brilha (janela acesa, lua).
- `placa(l,a,(x,w,h)=>..., cor)`: plaquinha 3D com texto; `txt` escreve nela. `tela(...)` é só o desenho, com `.desenha(f,chave)`, que só refaz quando a chave muda.
- `semente(n)` antes de cada cenário mantém o sorteio igual em todo quadro.

## Boneco
`pessoa({mulher,pele,cabelo,corte:'curto'|'longo'|'coque',barba,oculos,camisa,calca,sapato,manga,cab,fase})`. `fase` diferente em cada um evita respirar e piscar junto.

Pose, em radianos. E é a esquerda dele, D a direita:

| Chave | Faz |
|---|---|
| `x y z gira incl lado` | corpo inteiro |
| `tx ty tz` / `cx cy cz` | tronco / cabeça (x abaixa, y vira, z inclina) |
| `brE abE bgE` | braço para a frente, para o lado, giro |
| `coE cgE` | cotovelo, giro do antebraço |
| `mxE mgE mzE` | mão |
| `pxE paE joE` | coxa para a frente, abre, joelho |
| `boca` (-1 triste a 1.3 sorriso), `sob` (sobrancelha), `fecha` (olhos) | rosto |

- `anda(t,vel)` dá a caminhada; `SENTADO` é a base sentada; `mix(a,b,u)` mistura; `atua(t,[[tempo,pose],...])` anima.
- Objeto na mão: `p.J.maD.add(obj)`. A mão aponta para -y local. Celular para ele ler: `rotation.set(.12,0,Math.PI)`. Nota virada para a câmera: `rotation.set(Math.PI,0,0)`.
- As mãos são simplificadas (palma, bloco de dedos e polegar). Evite close de dedo.

## Mapa do Brasil
`window.BRASIL` traz vértices em longitude e latitude. `mapa()`, com pinos e arcos, está no exemplo do Pix.
