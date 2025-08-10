# Recorder Automata

O objeto Recorder opera como um autômato finito da seguinte forma:

$$
\Sigma = \{\text{keys}: \text{caracteres visíveis e teclas especias sempre pressionadas ou soltas}\} \\
Q = \mathbb{Z}
$$

Os estados do automato são referentes interpretados da seguinte forma:
- $q < 0 \Rightarrow$ Estato de comando: o recorder irá gravar as teclas precionadas como um comando. Como é o caso se o usuário pressionasse `<ctrl>+C`.
- $q \ge 0 \Rightarrow$ Estato de escrita: o recorder irá gravar as teclas precionadas como um texto a ser escrito de uma vez por meio do comando typewrite pelo objeto Player.

O estado aumenta ou diminui conforme as teclas são adicionadas á lista de teclas que compõem os comandos ou os textos a serem escritos.

Ou seja, a função de mudança de estado segue a forma:

$$
\delta: \Sigma \times Q \rightarrow Q \\
\delta(k, q)
$$
|key                               |$q<0$           |$q=0$          |$q>0$|
|:---------------------------------|:---------------|:--------------|:----|
|caracter pressionado              |$+c:\delta=q-1$|$+:\delta=1$  |$+:\delta=q+1$  |
|backspace pressionado             |$+c:\delta=q-1$|$+c:\delta=-1$|$-:\delta=q-1$  |
|insert pressionado                |$+c:\delta=q-1$|$i:\delta=0$  |$t0i:\delta=0$  |
|pause pressionado                 |$+c:\delta=q-1$|$w:\delta=0$  |$t0w:\delta=0$  |
|outro não caracter pressionado    |$+c:\delta=q-1$|$+c:\delta=-1$|$t0+c:\delta=-1$|
|caracter solto                    |$-:\delta=q+1$ |$\delta=0$    |$\delta=q$      |
|shift, ctrl, alt ou capslock solto|$0:\delta=0$   |$\delta=0$    |$\delta=q$      |
|outro não caracter solto          |$-:\delta=q+1$ |$\delta=0$    |$\delta=q$      |

Sendo os comandos $+, -, 0, t, c, p\text{ e }i$ os seguintes procedimentos:
|Símbolo|Comandos|
|:-|:-|
|$+$|Insere a tecla no fim da lista|
|$-$|Remove a última tecla da lista|
|$0$|Limpa a lista|
|$c$|Adiciona a ação `command`|
|$t$|Adiciona a ação `typewrite`|
|$w$|Adiciona a ação `wait`|
|$i$|Adiciona a ação `increment`|

Os procedimentos são feitos na ordem em que aparecem, ou seja, $t0w$ significa:
Adicionar `typewrite` depois limpar a lista e por fim adicionar `wait`.