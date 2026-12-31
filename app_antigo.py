import math
import random
import uuid
from flask import Flask, render_template, request
from flask_socketio import SocketIO

app = Flask(__name__)
app.config["SECRET_KEY"] = "segredo-jogo-blefe"
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

# --- LISTA DE PALAVRAS: (palavra, definicao, classe_gramatical) ---
# (Cole aqui a sua lista completa de palavras!)
palavras = [
    ("Almotolia", "Recipiente de metal com bico fino e comprido usado pra colocar oleo.", "substantivo feminino"),
    ("Escarpim", "Meia de tecido fino e leve usada por cima de outra meia.", "substantivo masculino"),
    ("Alféloa", "Doce feito de melaço ou açucar puxado em ponto de bala.", "substantivo feminino"),
    ("Marralhar", "Agir com malicia ou manha pra enganar ou convencer alguem.", "verbo intransitivo"),
    ("Engazopar", "Enganar, ludibriar ou passar a perna em alguém.", "verbo transitivo"),
    ("Cambito", "Vara com gancho na ponta usada pra puxar galho alto ou segurar carga.", "substantivo masculino"),
    ("Trempe", "Apoio de ferro com tres pes usado pra segurar panela no fogo.", "substantivo feminino"),
    ("Alcatruz", "Balde preso numa roda d agua usado pra puxar agua de poço.", "substantivo masculino"),
    ("Samburá", "Sesto de palha ou vime com tampa pra pescador guarda peixe.", "substantivo masculino"),
    ("Taramela", "Peça de madeira que gira pra trancar porta ou janela.", "substantivo feminino"),
    ("Bestunto", "Inteligência, juízo ou capacidade de raciocínio (geralmente em tom irônico).", "substantivo masculino"),
    ("Zurrapa", "Bebida ou vinho ruim demais, coisa de má qualidade.", "substantivo feminino"),
    ("Peralvilho", "Homem que se veste todo exagerado só pra chamar atenção.", "substantivo masculino"),
    ("Salsifré", "Pessoa esquisita, desengonçada ou com aparência engraçada.", "substantivo masculino"),
    ("Sovela", "Ferramenta pontuda de metal usada por sapateiro pra furar couro.", "substantivo feminino"),
    ("Sericaia", "Doce tradicional feito de ovos, leite, farinha e canela.", "substantivo feminino"),
    ("Abertada", "Abertura feita numa cerca ou muro pra passar gente ou animal.", "substantivo feminino"),
    ("Valdevinos", "Sujeito vagabundo, preguiçoso ou q gosta de arruma confusao.", "substantivo masculino"),
    ("Gomil", "Jarro de boca estreita usado pra servir água e lavar as mãos.", "substantivo masculino"),
    ("Barafustar", "Se agitar com força, se debater ou entrar num lugar de repente.", "verbo intransitivo"),
    ("Fateixa", "Pequena âncora de vários ganchos usada em barcos menores.", "substantivo feminino"),
    ("Abrunho", "Fruto pequeno e escuro parecido com ameixa e meio azedo.", "substantivo masculino"),
    ("Bilontra", "Pessoa esperta, malandra ou que vive às custas dos outros.", "substantivo masculino"),
    ("Madraço", "Cara muito preguiçoso que foge do trabalho.", "adjetivo / substantivo"),
    ("Tijuco", "Terreno encharcado e cheio de lama, brejo ou lamaçal.", "substantivo masculino"),
    ("Algar", "Cavidade natural, gruta ou fenda profunda formada em rochas.", "substantivo masculino"),
    ("Enxerga", "Colchão simples cheio de palha colocado no chão ou estrado.", "substantivo feminino"),
    ("Capilé", "Xarope doce com gosto de ervas ou frutas servido gelado.", "substantivo masculino"),
    ("Alfanje", "Espada curta de lâmina larga e curva.", "substantivo masculino"),
    ("Alforje", "Bolsa dupla de couro ou pano levada no ombro ou na sela.", "substantivo masculino"),
    ("Alguidar", "Vasilha de barro larga e rasa, usada para amassar pão ou lavar alimentos.", "substantivo masculino"),
    ("Almocreves", "Pessoa que toca animais de carga pra transportar mercadoria.", "substantivo masculino"),
    ("Alvíssaras", "Recompensa dada pra quem tras uma boa notiçia.", "substantivo feminino plural"),
    ("Amarfanhado", "Algo que está todo amassado ou enrugado.", "adjetivo"),
    ("Aranzel", "Discurso comprido, confuso ou cheio de enrolação.", "substantivo masculino"),
    ("Arrebol", "Cor avermelhada ou alaranjada das nuvens ao amanhecer ou entardecer.", "substantivo masculino"),
    ("Arrieiro", "Quem conduz tropa de burros ou mulas.", "substantivo masculino"),
    ("Azougue", "Nome antigo do mercúrio ou pessoa muito inquieta e agitada.", "substantivo masculino"),
    ("Bacamarte", "Arma de fogo antiga de cano curto e boca larga.", "substantivo masculino"),
    ("Badameco", "Sujeito sem importância, bobo ou intrometido.", "substantivo masculino"),
    ("Bainha", "Estojo onde se guarda a lâmina de uma espada ou faca.", "substantivo feminino"),
    ("Baldrame", "Base de tijolo ou concreto que segura as paredes de uma obra.", "substantivo masculino"),
    ("Bambolê", "Aro leve usado pra girar na sintura.", "substantivo masculino"),
    ("Bandalheira", "Coisa desonesta, falta de caráter ou pouca vergonha.", "substantivo feminino"),
    ("Bátega", "Pancada forte de chuva de repente, um aguaceiro.", "substantivo feminino"),
    ("Beldroega", "Planta rasteira comum, com folhas carnudas e comestíveis.", "substantivo feminino"),
    ("Bespada", "Mulher que fala muito, se intromete ou gosta de brigar.", "substantivo feminino"),
    ("Bichoca", "Ferida pequena, bolha ou furúnculo na pele.", "substantivo feminino"),
    ("Biruta", "Indicador da direção do vento feito de pano em formato de cone.", "substantivo feminino"),
    ("Bizarria", "Elegância, gentileza ou atitude generosa e nobre.", "substantivo feminino"),
    ("Bodega", "Taberna modesta, venda pequena ou lugar desarrumado.", "substantivo feminino"),
    ("Bolandeira", "Roda grande puxada por animais pra mover engenho de farinha.", "substantivo feminino"),
    ("Borralho", "Cinza quente que cobre a brasa do fogão a lenha ou lareira.", "substantivo masculino"),
    ("Botija", "Recipiente de barro ou metal de gargalo fino usado pra guardar líquido.", "substantivo feminino"),
    ("Bruma", "Nevoeiro leve que atrapalha um pouco a visão.", "substantivo feminino"),
    ("Bucha", "Tampão usado em armas antigas ou algo difícil de suportar.", "substantivo feminino"),
    ("Buril", "Ferramenta fina de aço usada pra gravar desenho em metal ou madeira.", "substantivo masculino"),
    ("Cabresto", "Peça de corda ou couro na cabeça do cavalo ou boi pra guiar.", "substantivo masculino"),
    ("Cacimba", "Poso raso cavado em chao umido pra junta agua.", "substantivo feminino"),
    ("Cafariz", "Fonte pequena de água, sinônimo antigo de chafariz.", "substantivo masculino"),
    ("Caipira", "Homem do campo ou estilo musical e cultural típico do interior.", "substantivo / adjetivo"),
    ("Calhambeque", "Carro velho, gasto ou caindo aos pedaços.", "substantivo masculino"),
    ("Camafeu", "Pedra ou joia talhada com o desenho de um rosto em relevo.", "substantivo masculino"),
    ("Cangalha", "Armação de madeira posta nas costas de animais pra prender carga.", "substantivo feminino"),
    ("Cantina", "Lugar onde se guarda comida ou um refeitório pequeno.", "substantivo feminino"),
    ("Capanga", "Bolsa pequena de couro usada a tiracolo; também segurança particular.", "substantivo feminino / masculino"),
    ("Caraminhola", "Ideia maluca, preocupação inventada ou penteado alto.", "substantivo feminino"),
    ("Caruncho", "Inseto pequeno q fura madeira velha ou o po que ele deixa.", "substantivo masculino"),
    ("Catraca", "Mecanismo que gira só pra um lado pra controlar passagem.", "substantivo feminino"),
    ("Cediço", "Algo que já está velho, gasto, repetitivo ou passado do ponto.", "adjetivo"),
    ("Cepa", "Tronco da videira ou base de onde brotam ramos; origem ou linhagem.", "substantivo feminino"),
    ("Chafurdar", "Rolar na lama ou viver no meio da sujeira.", "verbo intransitivo"),
    ("Chafariz", "Construção enfeitada de onde jorra água sem parar.", "substantivo masculino"),
    ("Chilique", "Ataque repentino de raiva, nervosismo ou desmaio exagerado.", "substantivo masculino"),
    ("Cicatriz", "Marca que fica na pele depois que um corte ou ferida sara.", "substantivo feminino"),
    ("Cizânia", "Desentendimento, briga ou discórdia semeada entre pessoas.", "substantivo feminino"),
    ("Colmeia", "Caza das abelhas feita com favos de cera.", "substantivo feminino"),
    ("Combuca", "Recipiente feito de cabaça ou tigela funda pra servir caldo.", "substantivo feminino"),
    ("Cominho", "Tempero cheiroso feito das sementes secas de uma planta.", "substantivo masculino"),
    ("Coriscar", "Soltar raio ou relâmpago, brilhar bem rápido.", "verbo intransitivo"),
    ("Cornija", "Moldura saliente que arremata a parte superior de uma parede ou edifício.", "substantivo feminino"),
    ("Coturno", "Bota alta de cano firme muito usada por militares.", "substantivo masculino"),
    ("Covo", "Cesto cilíndrico de boca estreita usado pra pegar peixe.", "substantivo masculino"),
    ("Crepúsculo", "Claridade suave do céu logo depois do pôr do sol ou antes de nascer.", "substantivo masculino"),
    ("Cumbuca", "Recipiente redondo e fundo usado pra servir comida ou líquido.", "substantivo feminino"),
    ("Dédalo", "Labirinto complexo ou situação muito difícil de resolver.", "substantivo masculino"),
    ("Definhar", "Perder forças, emagrecer ou murchar aos poucos.", "verbo intransitivo"),
    ("Desalinho", "Falta de ordem, bagunça ou aparência descuidada.", "substantivo masculino"),
    ("Desfaçatez", "Falta de vergonha, sinismo ou atrevimento.", "substantivo feminino"),
    ("Diapasão", "Pecinha de metal em forma de garfo usada pra afinar instrumentos.", "substantivo masculino"),
    ("Dindim", "Dinheiro (em linguagem popular) ou picolé servido em saquinho.", "substantivo masculino"),
    ("Dobradinha", "Prato feito com bucho de boi ou duas vitórias seguidas.", "substantivo feminino"),
    ("Donaire", "Elegância no jeito de andar, se vestir ou se comportar.", "substantivo masculino"),
    ("Eflúvio", "Cheiro suave, perfume leve que se espalha no ar.", "substantivo masculino"),
    ("Embevecido", "Que está encantado, admirado ou viajando em algo.", "adjetivo"),
    ("Empáfia", "Orgulho exagerado, arrogância ou pretensão.", "substantivo feminino"),
    ("Encafifar", "Ficar pensativo, desconfiado ou com vergonha de algo.", "verbo intransitivo"),
    ("Engodo", "Isca usada pra pegar animal ou truque pra engana alguem.", "substantivo masculino"),
    ("Entalhe", "Corte ou desenho feito direto na madeira ou na pedra.", "substantivo masculino"),
    ("Escaravelho", "Besouro de casco duro que costuma rolar bolas de cocô.", "substantivo masculino"),
    ("Escárnio", "Zombaria cruel, desprezo ou sarcasmo contra alguém.", "substantivo masculino"),
    ("Esmeril", "Pedra áspera usada pra afiar e polir metal.", "substantivo masculino"),
    ("Espelunca", "Lugar sujo, escuro, caindo aos pedaços ou de má aparência.", "substantivo feminino"),
    ("Espoletar", "Disparar, começar de repente ou fazer algo explodir.", "verbo transitivo"),
    ("Estapafúrdio", "Absurdo, esquisito, sem sentido ou exagerado.", "adjetivo"),
    ("Estilete", "Faca pequena de lâmina retrátil usada para cortes precisos.", "substantivo masculino"),
    ("Estribo", "Apoio de metal preso na sela onde quem anda a cavalo firma o pé.", "substantivo masculino"),
    ("Estultice", "Ato de tolice, bobagem ou falta de inteligência.", "substantivo feminino"),
    ("Exultar", "Sentir ou mostrar muita alegria e satisfação.", "verbo intransitivo"),
    ("Fandango", "Dança popular animada ou festa muito barulhenta.", "substantivo masculino"),
    ("Farnel", "Provisão de alimentos levada para comer durante uma viagem.", "substantivo masculino"),
    ("Farpa", "Pedaço pequeno e pontudo de madeira ou metal, ou comentário irônico.", "substantivo feminino"),
    ("Fatuo", "Algo vão, passageiro ou pessoa que se acha mais do que é.", "adjetivo"),
    ("Feitiço", "Encantamento ou prática mágica ligada a poderes ocultos.", "substantivo masculino"),
    ("Fiasco", "Fracasso completo, situação constrangedora ou grande decepção.", "substantivo masculino"),
    ("Filigrana", "Trabalho delicado feito com fios finos de ouro ou prata.", "substantivo feminino"),
    ("Flâmula", "Bandeirinha triangular usada pra enfeite ou sinalização.", "substantivo feminino"),
    ("Fornalha", "Lugar fechado onde se queima lenha ou carvão pra gerar calor.", "substantivo feminino"),
    ("Frazão", "Homem muito alto ou que fala formal demais.", "substantivo masculino"),
    ("Fugaz", "Que passa muito rapido, coisa breve e pasageira.", "adjetivo"),
    ("Gaiola", "Estrutura com grades usada para manter aves ou outros animais.", "substantivo feminino"),
    ("Gargalo", "Parte estreita de uma garrafa ou ponto que atrasa um processo.", "substantivo masculino"),
    ("Gazua", "Ferramenta fina usada pra abrir fechadura sem chave.", "substantivo feminino"),
    ("Ginete", "Cavalo ágil e bem treinado ou o cara que monta nele.", "substantivo masculino"),
    ("Gorgolejo", "Barulho que o liquido faz qdo sai de um gargalo fino.", "substantivo masculino"),
    ("Gralha", "Ave de plumagem escura conhecida pelo canto alto e repetitivo.", "substantivo feminino"),
    ("Grilhão", "Corrente grossa de ferro usada pra prender alguém ou algo.", "substantivo masculino"),
    ("Grotão", "Vale fundo e estreito entre montanhas ou lugar bem afastado.", "substantivo masculino"),
    ("Abantesma", "Fantasma, assombração ou figura assustadora e enorme.", "substantivo masculino / feminino"),
    ("Abatimento", "Desânimo profundo ou desconto no valor de uma dívida.", "substantivo masculino"),
    ("Abcesso", "Acúmulo de pus em alguma parte do corpo por infecção.", "substantivo masculino"),
    ("Abjurgação", "Renúncia formal a uma crença ou juramento.", "substantivo feminino"),
    ("Abóbada", "Teto curvo em forma de arco feito de pedra ou tijolo.", "substantivo feminino"),
    ("Acatar", "Obedecer, respeitar ou cumprir uma ordem ou decisão.", "verbo transitivo"),
    ("Acedia", "Preguiça da alma, desanimo total ou falta de vontade de faze algo.", "substantivo feminino"),
    ("Acharque", "Pequena poça de água suja ou terreno muito úmido.", "substantivo masculino"),
    ("Acicate", "Espora usada pra apressar cavalo ou um estímulo e provocação.", "substantivo masculino"),
    ("Açoite", "Chicote de couro ou a lapada dada com ele.", "substantivo masculino"),
    ("Adaga", "Arma branca curta parecida com um punhal de dois cortes.", "substantivo feminino"),
    ("Adargada", "Golpe dado com escudo antigo ou defesa contra ataque.", "substantivo feminino"),
    ("Adejamento", "Movimento suave de bater as asas ao voar.", "substantivo masculino"),
    ("Admoestar", "Chamar a atenção de alguém com firmeza ou dar um aviso.", "verbo transitivo"),
    ("Adrede", "De propósito, com intenção ou antes da hora.", "advérbio"),
    ("Adulação", "Elogio exagerado e intereseiro só pra agradar alguem.", "substantivo feminino"),
    ("Adufe", "Pandeirinho quadrado tradicional usado em festas populares.", "substantivo masculino"),
    ("Afã", "Esforço muito grande, pressa ou preocupação constante.", "substantivo masculino"),
    ("Afoito", "Corajoso, ousado ou que faz as coisas sem pensar direito.", "adjetivo"),
    ("Agatanhar", "Arranhar com as unhas ou subir em algum lugar com dificuldade.", "verbo transitivo"),
    ("Agouro", "Sinal de má sorte, presságio ou coisa ruim pra acontecer.", "substantivo masculino"),
    ("Aguazil", "Antigo oficial de justiça ou chefe da polícia local.", "substantivo masculino"),
    ("Alabarda", "Arma antiga de haste longa com lâmina de machado e ponta.", "substantivo feminino"),
    ("Alacridade", "Alegria animada, entusiasmo e vontade de agir.", "substantivo feminino"),
    ("Alarido", "Gritaria confusa, barulho alto de multidão ou confusão.", "substantivo masculino"),
    ("Alazão", "Cavalo de pelo avermelhado ou castanho dourado.", "substantivo masculino / adjetivo"),
    ("Alcaçuz", "Planta de rais docinha usada em balas e chas.", "substantivo masculino"),
    ("Alcofa", "Cesto flexível de palha ou esparto com duas alças.", "substantivo feminino"),
    ("Alcorão", "Livro sagrado da religião islâmica.", "substantivo masculino"),
    ("Alcoviteiro", "Pessoa que leva e traz segredo ou fofoca, um mexeriqueiro.", "substantivo masculino / adjetivo"),
    ("Aldraba", "Argola de ferro presa na porta pra bater e chamar alguém.", "substantivo feminino"),
    ("Aleive", "Calúnia, mentira grave ou traição disfarçada.", "substantivo masculino"),
    ("Algaravia", "Fala confusa e difícil de entender; barulheira de vozes.", "substantivo feminino"),
    ("Algema", "Argola de metal usada pra prender os pulsos de alguém.", "substantivo feminino"),
    ("Alhures", "Em outro lugar, em algum ponto diferente.", "advérbio"),
    ("Aljava", "Estojo comprido usado nas costas ou cintura pra guarda flechas.", "substantivo feminino"),
    ("Almanaque", "Livro anual com calendário, curiosidades e dados variados.", "substantivo masculino"),
    ("Almofariz", "Vasilha funda e resistente usada para moer ou triturar ingredientes.", "substantivo masculino"),
    ("Almuadem", "Pessoa que chama os muçulmanos pra rezar nas mesquitas.", "substantivo masculino"),
    ("Alpercata", "Sandália simples de sola fina presa com tiras de couro.", "substantivo feminino"),
    ("Alquimia", "Prática antiga que misturava química e magia tentando fazer ouro.", "substantivo feminino"),
    ("Altivez", "Orgulho excessivo, postura arrogante ou grande dignidade.", "substantivo feminino"),
    ("Aluvião", "Depósito de areia e terra trazido pela correnteza dos rios.", "substantivo feminino / masculino"),
    ("Alvedrio", "Vontade própria ou liberdade de escolher o que fazer.", "substantivo masculino"),
    ("Amálgama", "Mistura de várias coisas diferentes ou liga de mercúrio com metal.", "substantivo masculino"),
    ("Amainar", "Diminuir a força do vento, da chuva ou de uma raiva.", "verbo intransitivo / transitivo"),
    ("Amolador", "Quem afia facas e tesouras ou um cara chato e insistente.", "substantivo masculino / adjetivo"),
    ("Anacoreta", "Pessoa que vive completamente isolada por motivos religiosos.", "substantivo masculino / feminino"),
    ("Anátema", "Condenação grave, maldição ou rejeição total a alguém.", "substantivo masculino"),
    ("Ancinho", "Ferramenta de jardim com dentes pra juntar folha e terra.", "substantivo masculino"),
    ("Andaime", "Armação provisória de metal ou madeira pra trabalhar no alto.", "substantivo masculino"),
    ("Andrajo", "Roupa muito velha, rasgada e suja, um trapo.", "substantivo masculino"),
    ("Anelo", "Desejo muito forte, sonho ou aspiração profunda.", "substantivo masculino"),
    ("Anfiteatro", "Construção redonda ou em meio círculo com arquibancadas em volta.", "substantivo masculino"),
    ("Antanho", "Tempo pasado, no ano anterior ou em epocas antigas.", "advérbio / substantivo"),
    ("Antídoto", "Substância usada pra cortar o efeito de um veneno.", "substantivo masculino"),
    ("Antípoda", "Lado exatamente oposto da Terra ou alguém com ideia contrária.", "substantivo / adjetivo"),
    ("Apanágio", "Qualidade característica, privilégio ou atributo próprio de alguém.", "substantivo masculino"),
    ("Apátrida", "Pessoa que não tem nacionalidade de nenhum país.", "substantivo / adjetivo"),
    ("Apêndice", "Parte a mais colocada no fim de um livro ou órgão do corpo.", "substantivo masculino"),
    ("Apodítico", "Coisa evidente, incontestável, que não deixa dúvida.", "adjetivo"),
    ("Apologia", "Discurso ou texto feito pra defender ou elogiar alguma coisa.", "substantivo feminino"),
    ("Apócrifo", "Texto ou obra cuja autoria verdadeira é duvidosa ou falsa.", "adjetivo"),
    ("Apoteose", "Glória máxima, consagração ou final grandioso de um espetáculo.", "substantivo feminino"),
    ("Apreço", "Sentimento de estima, consideração ou respeito por alguém.", "substantivo masculino"),
    ("Aprisco", "Cercado ou curral onde se guardao ovelhas e cabras.", "substantivo masculino"),
    ("Aqueduto", "Construção em forma de canal ou ponte pra levar água.", "substantivo masculino"),
    ("Arapuca", "Armadilha simples feita de varetas para capturar aves.", "substantivo feminino"),
    ("Aratu", "Tipo de caranguejo pequeno que vive nos mangues.", "substantivo masculino"),
    ("Arbítrio", "Decisão baseada na vontade própria ou na autoridade de alguém.", "substantivo masculino"),
    ("Arcabouço", "Estrutura principal ou esqueleto que segura alguma coisa.", "substantivo masculino"),
    ("Arcano", "Segredo fundo, mistério antigo ou coisa difícil de entender.", "substantivo masculino / adjetivo"),
    ("Ardis", "Truques, planos espertos ou armadilhas usadas para enganar.", "substantivo masculino plural"),
    ("Areópago", "Tribunal antigo de Atenas ou reunião de gente muito sábia.", "substantivo masculino"),
    ("Arfar", "Respirar cansado e ofegante ou balançar o barco nas ondas.", "verbo intransitivo"),
    ("Argamassa", "Mistura de simento, areia e agua usada pra assentar tijolo.", "substantivo feminino"),
    ("Argúcia", "Agilidade mental, esperteza ou raciocínio rápido.", "substantivo feminino"),
    ("Arpão", "Lança com farpa na ponta usada para pescar peixes grandes.", "substantivo masculino"),
    ("Arrabalde", "Bairro longe do centro, subúrbio ou arredores de uma cidade.", "substantivo masculino"),
    ("Arreata", "Corda ou correia usada pra prender animais uns nos outros.", "substantivo feminino"),
    ("Arrefecer", "Ficar frio, perder o entusiasmo, a força ou a intensidade.", "verbo intransitivo / transitivo"),
    ("Arremedo", "Imitação malfeita, grotesca ou engraçada de alguma coisa.", "substantivo masculino"),
    ("Arribar", "Chegar ao porto; levantar voo ou partir às pressas.", "verbo intransitivo"),
    ("Arroio", "Riacho pequeno e estreito de água corrente.", "substantivo masculino"),
    ("Arrufo", "Briguinha boba, amuo ou chateação rápida entre namorados.", "substantivo masculino"),
    ("Assecla", "Seguidor fiel, partidário ou capanga de alguém poderoso.", "substantivo masculino / feminino"),
    ("Assento", "Lugar pra senta ou registro oficial em livro ou documento.", "substantivo masculino"),
    ("Assobiar", "Produzir som agudo soltando ar entre os lábios.", "verbo intransitivo / transitivo"),
    ("Assomo", "Acesso repentino de sentimento, tipo raiva ou entusiasmo.", "substantivo masculino"),
    ("Astrolábio", "Instrumento antigo de navegação usado pra medir a posição dos astros.", "substantivo masculino"),
    ("Atalho", "Caminho mais curto entre dois lugares.", "substantivo masculino"),
    ("Atarraxar", "Apertar ou enroscar bem um parafuso ou porca.", "verbo transitivo"),
    ("Atavismo", "Reaparecimento de traços físicos ou comportamentais de antepassados.", "substantivo masculino"),
    ("Atilado", "Inteligente, atento, esperto ou de raciocínio rápido.", "adjetivo"),
    ("Atoarda", "Boato sem fundamento, fofoca ou notícia falsa espalhada.", "substantivo feminino"),
    ("Atônito", "Que ficou sem reação, muito espantado ou chocado.", "adjetivo"),
    ("Átrio", "Pátio interno ou saguão de entrada de um prédio.", "substantivo masculino"),
    ("Atrito", "Resistência ao movimento entre duas superfícies; desentendimento.", "substantivo masculino"),
    ("Augúrio", "Sinal do futuro, previsão ou presságio.", "substantivo masculino"),
    ("Auréola", "Círculo de luz desenhado em sima da cabeça de santos.", "substantivo feminino"),
    ("Austero", "Rigoroso, sério, simples e sem luxos ou exageros.", "adjetivo"),
    ("Avarento", "Pessoa muito apegada ao dinheiro que evita gastar.", "adjetivo / substantivo"),
    ("Avena", "Pequena flauta pastoril feita antigamente de talo de cereal.", "substantivo feminino"),
    ("Aviltar", "Rebaixar, humilhar, desvalorizar ou tirar a dignidade de algo.", "verbo transitivo"),
    ("Avistar", "Enxergar algo de longe ou perceber pela primeira vez.", "verbo transitivo"),
    ("Axila", "Parte debaixo do braço junto ao ombro.", "substantivo feminino"),
    ("Azagaia", "Lança curta e leve usada antigamente pra jogar.", "substantivo feminino"),
    ("Azêmola", "Animal de carga (como mula ou burro); pessoa muito teimosa.", "substantivo feminino"),
    ("Azevim", "Arbusto de folha espinhosa e frutinha vermelha, símbolo do Natal.", "substantivo masculino"),
    ("Azimute", "Ângulo usado na navegação pra indicar direção a partir do norte.", "substantivo masculino"),
    ("Babela", "Grande confusão, barulho ou lugar onde ninguém se entende.", "substantivo feminino"),
    ("Babugem", "Grama nova que nasce depois da chuva ou camada fina de sujeira.", "substantivo feminino"),
    ("Báculo", "Cajado curvado usado por bispos ou pastores.", "substantivo masculino"),
    ("Bagaço", "Resto fibroso que sobra depois de espremer fruta ou cana.", "substantivo masculino"),
    ("Bagatela", "Coisa de quase nenhum valor, bobagem ou insignificância.", "substantivo feminino"),
    ("Balandrau", "Túnica comprida com capuz usada por antigos religiosos.", "substantivo masculino"),
    ("Balaústre", "Coluna pequena que segura corrimão e varanda.", "substantivo masculino"),
    ("Balbúrdia", "Desordem grande, barulheira, confusão ou bagunça generalizada.", "substantivo feminino"),
    ("Balda", "Defeito habitual, mania ruim ou fraqueza de caráter.", "substantivo feminino"),
    ("Baldio", "Terreno vazio e abandonado, sem uso ou sem plantação.", "adjetivo"),
    ("Baluarte", "Fortificação antiga de defesa ou pessoa q defende uma ideia.", "substantivo masculino"),
    ("Banzo", "Tristeza profunda e saudade da terra onde nasceu.", "substantivo masculino"),
    ("Barafunda", "Desordem, mistura confusa de coisas ou grande agitação.", "substantivo feminino"),
    ("Barão", "Título de nobreza que fica entre visconde e cavaleiro.", "substantivo masculino"),
    ("Barbicacho", "Fita ou correia presa no chapéu que passa embaixo do queixo.", "substantivo masculino"),
    ("Bardana", "Planta medicinal de folha grande e fruto cheio de espinho.", "substantivo feminino"),
    ("Barlavento", "Lado de onde sopra o vento em relação a um barco.", "substantivo masculino"),
    ("Barregã", "Palavra antiga pra dizer amante ou concubina.", "substantivo feminino"),
    ("Barrilete", "Pequeno barril de madeira usado para líquidos.", "substantivo masculino"),
    ("Basalto", "Pedra vulcânica escura e muito dura usada em calçamento.", "substantivo masculino"),
    ("Bastião", "Parte saliente de uma fortaleza ou defensor firme de uma causa.", "substantivo masculino"),
    ("Batina", "Roupa comprida e fechada usada normalmente por padres.", "substantivo feminino"),
    ("Baú", "Caixa grande de madeira ou metal usada pra guardar roupa.", "substantivo masculino"),
    ("Bazar", "Loja variada que vende de tudo ou mercado oriental.", "substantivo masculino"),
    ("Beato", "Pessoa muito religiosa ou título dado antes da canonização.", "adjetivo / substantivo"),
    ("Bedelho", "Pessoa intrometida ou dar palpite onde não foi chamado.", "substantivo masculino"),
    ("Beicinho", "Gesto de empurra os lábios pra fora mostrando chateação.", "substantivo masculino"),
    ("Beleza", "Qualidade do que é bonito ou agrada aos sentidos.", "substantivo feminino"),
    ("Beligerante", "Que está em guerra, gosta de brigar ou age com hostilidade.", "adjetivo / substantivo"),
    ("Beliscão", "Ato de apertar a pele com as pontas dos dedos.", "substantivo masculino"),
    ("Benesse", "Favor, benefício, privilégio ou vantagem ganha sem esforço.", "substantivo feminino"),
    ("Beneplácito", "Aprovação, consentimento ou permissão dada por alguém.", "substantivo masculino"),
    ("Berloque", "Pingentinho decorativo pendurado em pulseiras.", "substantivo masculino"),
    ("Bruxuleio", "Luz fraca e trêmula, como a de uma vela prestes a apagar.", "substantivo masculino"),
    ("Bigorna", "Bloco pesado de ferro onde o ferreiro bate o metal quente.", "substantivo feminino"),
    ("Bilhete", "Mensagem curta escrita no papel ou ingresso e passagem.", "substantivo masculino"),
    ("Birosca", "Bar pequeno e simples, venda antiga ou boteco de esquina.", "substantivo feminino"),
    ("Bisnaga", "Tubo molinho pra cremes ou tipo de pão comprido.", "substantivo feminino"),
    ("Bita", "Poste grosso no cais onde se amarra cabo de navio.", "substantivo feminino"),
    ("Blasfêmia", "Palavra ou ato considerado ofensivo a coisas sagradas.", "substantivo feminino"),
    ("Blusão", "Casaco largo que fecha na cintura ou nos punhos.", "substantivo masculino"),
    ("Boçal", "Pessoa ignorante, grosseira, sem educação ou muito ingênua.", "adjetivo / substantivo"),
    ("Boceta", "Antiga caixa pequena de madeira ou metal pra guardar joia ou rapé.", "substantivo feminino"),
    ("Bochincho", "Festa animada e barulhenta, baile simples ou briga pequena.", "substantivo masculino"),
    ("Bodoque", "Estilingue ou pequeno arco que joga bolas de barro.", "substantivo masculino"),
    ("Boêmio", "Pessoa que gosta de curtir a noite, bares, música e liberdade.", "adjetivo / substantivo"),
    ("Bólido", "Meteoro muito brilhante ou carro de corrida muito rápido.", "substantivo masculino"),
    ("Borboleta", "Inseto de asa colorida ou peça de rosca em forma de asa.", "substantivo feminino"),
    ("Bordão", "Cajado de caminhada ou frase q alguem sempre repete.", "substantivo masculino"),
    ("Borra", "Resíduo grosso que fica no fundo do café ou do vinho.", "substantivo feminino"),
    ("Botafé", "Pessoa crédula demais que confia em qualquer promessa.", "substantivo / adjetivo"),
    ("Botocudo", "Referência a povos indígenas que usavam discos de madeira nos lábios.", "substantivo / adjetivo"),
    ("Bozal", "Mordaça ou peça usada no focinho de animal pra não morder.", "substantivo masculino"),
    ("Brado", "Grito muito alto e forte, pedido urgente ou exclamação.", "substantivo masculino"),
    ("Braga", "Argola de ferro presa na perna de prisioneiros antigos.", "substantivo feminino"),
    ("Branco", "Cor clara ou espaço vazio sem texto.", "adjetivo / substantivo"),
    ("Brasão", "Escudo com símbolos que representam uma família, cidade ou clube.", "substantivo masculino"),
    ("Brevidade", "Qualidade do que dura pouco tempo ou é resumido.", "substantivo feminino"),
    ("Bricabraque", "Coleção variada de coisas antigas, enfeites e quinquilharias.", "substantivo masculino"),
    ("Broa", "Pão ou bolo firme feito normalmente de farinha de milho.", "substantivo feminino"),
    ("Brocado", "Tecido grosso e chique com desenhos tecidos em relevo.", "substantivo masculino"),
    ("Brunir", "Polir metal ou pedra até ficar muito liso e brilhante.", "verbo transitivo"),
    ("Aboiz", "Armadilha antiga feita de laços ou rede usada pra pegar passarinho.", "substantivo masculino"),
    ("Acafelar", "Cobrir uma parede com reboco ou esconder um segredo bem guardado.", "verbo transitivo"),
    ("Açoima", "Multa ou castigo antigo aplicado a quem deixava o gado invadir o terreno alheio.", "substantivo feminino"),
    ("Aduela", "Cada uma das tábuas curvas que formam o corpo de um barril de madeira.", "substantivo feminino"),
    ("Aferrolhar", "Trancar a porta ou janela com ferrolho, deixando tudo bem fechado.", "verbo transitivo"),
    ("Agatanhado", "Todo arranhado pelas unhas ou com a pele cheia de marcas.", "adjetivo"),
    ("Alambor", "Inclinação dada ao muro de uma fortaleza pra dificultar o ataque inimigo.", "substantivo masculino"),
    ("Albardão", "Sela rústica e acolchoada posta no lombo de mulas ou burros de carga.", "substantivo masculino"),
    ("Alborque", "Troca direta ou negócio simples feito entre pessoas no interior.", "substantivo masculino"),
    ("Alcavuz", "Cano subterrâneo ou vala coberta usada para escoar água da chuva.", "substantivo masculino"),
    ("Alcornoque", "Árvore que fornece a cortiça; também usada pra chamar alguém de bobo.", "substantivo masculino"),
    ("Alferce", "Ferramenta parecida com uma enxada de ponta fina pra quebrar terra dura.", "substantivo masculino"),
    ("Algarismo", "Símbolo numérico usado pra representar qualquer quantidade na matemática.", "substantivo masculino"),
    ("Algibe", "Reservatório subterrâneo que armazena água da chuva, parecido com uma cisterna.", "substantivo masculino"),
    ("Aljibe", "Tanque antigo feito de pedra para guardar água potável em castelos ou casas.", "substantivo masculino"),
    ("Almocafre", "Enxada pequena de cabo curto usada pra limpar erva daninha entre plantas.", "substantivo masculino"),
    ("Almondega", "Bolinho de carne moida temperado que cozinha no molho.", "substantivo feminino"),
    ("Alporcar", "Enterrar um galho de planta ainda preso no pé pra ele criar raiz e virar muda.", "verbo transitivo"),
    ("Altar-mor", "O altar principal e mais importante que fica no fundo da igreja.", "substantivo masculino"),
    ("Alvoroço", "Agitação repentina, barulho e correria provocados por uma novidade ou susto.", "substantivo masculino"),
    ("Amazelado", "Coberto de feridas, machucados ou manchas escuras na pele.", "adjetivo"),
    ("Ameixeira", "Árvore frutífera que produz ameixas.", "substantivo feminino"),
    ("Amolgar", "Fazer um amassado numa lata, carro ou superfície de metal.", "verbo transitivo"),
    ("Anfibologia", "Ambiguidade na frase que permite duas interpretações diferentes ao mesmo tempo.", "substantivo feminino"),
    ("Angu", "Pirão grosso feito de fubá de milho cozido só com água e sal.", "substantivo masculino"),
    ("Antolhos", "Peças de couro postas ao lado dos olhos do cavalo pra ele olhar só pra frente.", "substantivo masculino plural"),
    ("Apodar", "Colocar apelido em alguém ou fazer uma comparação meio irônica.", "verbo transitivo"),
    ("Apoptose", "Processo natural de morte celular programada em organismos multicelulares.", "substantivo feminino"),
    ("Arcaísmo", "Palavra ou expressão muito antiga que quase ninguém usa mais hoje em dia.", "substantivo masculino"),
    ("Arredar", "Afastar um objeto pro lado ou desistir de uma ideia que tinha.", "verbo transitivo"),
    ("Arrocho", "Aperto muito forte numa corda ou período de grande dificuldade financeira.", "substantivo masculino"),
    ("Assoalho", "Piso de madeira feito com tabuas pregadas numa caza.", "substantivo masculino"),
    ("Astúcia", "Espertesa ou habilidade pra enganar e sair por cima.", "substantivo feminino"),
    ("Atabafar", "Abafar um escândalo ou esconder um segredo pra ninguém descobrir.", "verbo transitivo"),
    ("Atarantado", "Pessoa que tá tão agitada e confusa que não sabe o que fazer.", "adjetivo"),
    ("Atinente", "Que diz respeito a algo ou tem relação direta com um assunto.", "adjetivo"),
    ("Atoleiro", "Lamaçal fundo onde roda de carro ou pata de animal fica presa.", "substantivo masculino"),
    ("Aturdir", "Deixar alguém tonto, confuso ou sem reação por causa de barulho ou pancada.", "verbo transitivo"),
    ("Aureolar", "Cercar a cabeça ou algo com um círculo brilhante de luz.", "verbo transitivo"),
    ("Avacalhar", "Estragar a seriedade de uma coisa ou fazer bagunça fora de hora.", "verbo transitivo"),
    ("Avanhandava", "Nome dado a uma queda de água forte ou cachoeira ruidosa.", "substantivo feminino"),
    ("Azabumbado", "Que ficou muito espantado, atordoado ou meio bobo com um susto.", "adjetivo"),
    ("Azarado", "Pessoa que sempre da asar e parece que nada sai serto.", "adjetivo"),
    ("Azeiteiro", "Recipiente pequeno de mesa usado pra servir azeite na comida.", "substantivo masculino"),
    ("Azeviche", "Pedra fóssil bem preta e brilhante usada pra fazer anel e colar antigo.", "substantivo masculino"),
    ("Bateia", "Vasilha de madeira ou metal em forma de cone usada pra lavar areia e procurar ouro em rio.", "substantivo feminino"),
    ("Berbequim", "Ferramenta antiga de carpinteiro com manivela usada pra fura madeira na mao.", "substantivo masculino"),
    ("Bretão", "Natural da Bretanha ou raça antiga de cavalo forte usada pra puxar carroça.", "substantivo / adjetivo"),
    ("Bafório", "Bafo quente ou cheiro forte e abafado que sai de algum lugar fechado.", "substantivo masculino"),
    ("Bambolinar", "Andar cambaleando, torto ou balançando de um lado pro outro sem firmeza.", "verbo intransitivo"),
    ("Barbacã", "Muro baixo e reforçado construído à frente da muralha principal para proteção de uma fortaleza.", "substantivo feminino"),
    ("Barda", "Cerca viva feita de espinhos ou armadura antiga que cobria o peito do cavalo.", "substantivo feminino"),
    ("Bacelo", "Ramo novo de videira cortado pra plantar e fazer outra muda.", "substantivo masculino"),
    ("Bacio", "Recipiente antigo deixado embaixo da cama pra fazer xixi de noite.", "substantivo masculino"),
    ("Bácoro", "Porquinho novo que ainda tá mamando na porca.", "substantivo masculino"),
    ("Badalar", "Tocar o sino forte ou ficar comentando e espalhando noticia por ai.", "verbo intransitivo"),
    ("Bafafá", "Confusão, briga barulhenta ou escândalo envolvendo várias pessoas.", "substantivo masculino"),
    ("Baiuca", "Barzinho simples, venda pequena ou lugar bem humilde.", "substantivo feminino"),
    ("Baldeação", "Ato de trocar de ônibus, trem ou metrô no meio do caminho.", "substantivo feminino"),
    ("Balir", "Soltar o som típico de ovelhas e cabras.", "verbo intransitivo"),
    ("Balofa", "Pessoa muito inchada, gorda ou que se acha mais importante do que é.", "adjetivo"),
    ("Bamburral", "Mato fechado e emaranhado cheio de espinhos no meio do campo.", "substantivo masculino"),
    ("Banzeiro", "Agitação da água em rios grandes causada por barco ou vento forte.", "substantivo masculino"),
    ("Basbaque", "Sujeito bobo, ingênuo ou que fica olhando as coisas de boca aberta.", "substantivo masculino"),
    ("Batuque", "Som rítmico feito com tambores ou batendo em objetos.", "substantivo masculino"),
    ("Bazófia", "Gabaçao, conversa fiada de quem fica se achando mais do que é.", "substantivo feminino"),
    ("Befas", "Zombarias ou risadas debochadas feitas contra alguém.", "substantivo feminino plural"),
    ("Beldade", "Mulher muito bonita ou algo de grande beleza.", "substantivo feminino"),
    ("Biboca", "Lugar muito pequeno, simples, escondido ou difícil de achar.", "substantivo feminino"),
    ("Bico-de-lacre", "Passarinho bem pequeno conhecido pelo bico vermelho vivo.", "substantivo masculino"),
    ("Biltre", "Sujeito sem carater, desonesto ou pessoa muito ruim.", "substantivo masculino"),
    ("Biriba", "Pessoa sem importância, aprendiz ou quem vive fazendo favor pros outros.", "substantivo masculino"),
    ("Bisbilhotar", "Ficar espiando ou querendo saber da vida dos outros sem ser chamado.", "verbo intransitivo"),
    ("Biso", "Pedido repetido feito pelo público pra um cantor repetir a música.", "substantivo masculino"),
    ("Blasonar", "Ficar se gabando, contando vantagem ou exagerando os próprios feitos.", "verbo intransitivo"),
    ("Bojudo", "Que tem barriga grande ou formato bem arredondado e estufado.", "adjetivo"),
    ("Borralheira", "Mulher que cuida do borralho, ou seja, das cinzas quentes do fogão.", "substantivo feminino"),
    ("Bramir", "Soltar grito forte, rugido ou fazer barulho muito alto como o mar revolto.", "verbo intransitivo"),
    ("Breguete", "Objeto pequeno, enfeite sem valor ou coisa qualquer que a pessoa não sabe o nome.", "substantivo masculino"),
    ("Brete", "Corredor estreito de madeira onde o gado passa um por um na fazenda.", "substantivo masculino"),
    ("Brida", "Rédea ou peça de couro presa no freio do cavalo pra controlar o animal.", "substantivo feminino"),
    ("Brocélia", "Espécie de bolsa antiga ou cesta pequena usada pra levar mantimentos.", "substantivo feminino"),
    ("Bruaca", "Bolsa grande de couro levada no lombo de burro pra transportar carga.", "substantivo feminino"),
    ("Bucolismo", "Estilo de vida simples e tranquilo ligado à natureza e ao campo.", "substantivo masculino"),
    ("Bujão", "Recipiente cilíndrico fechado usado pra guardar gás ou líquido sob pressão.", "substantivo masculino"),
    ("Bulcão", "Nuvem escura e pesada que anuncia chuva forte ou tempestade.", "substantivo masculino"),
    ("Burburinhar", "Fazer barulho baixo e seguido de vozes conversando ao mesmo tempo.", "verbo intransitivo"),
    ("Burel", "Tecido grosso e áspero de lã escura, usado antigamente por monges e camponeses.", "substantivo masculino"),
    ("Buzinaço", "Barulheira feita por várias pessoas apertando a buzina do carro em protesto.", "substantivo masculino"),
    ("Cabidela", "Prato tradicional de galinha cozida no próprio sangue e vinagre.", "substantivo feminino"),
    ("Caboclo", "Pessoa do interior ou mistura de indígena com branco.", "substantivo / adjetivo"),
    ("Cabriola", "Salto rápido e meio desajeitado dado por criança ou animal.", "substantivo feminino"),
    ("Caçamba", "Parte traseira basculante de caminhão onde carrega terra ou entulho.", "substantivo feminino"),
    ("Zangarra", "Mulher muito brava que vive resmungando ou procurando confusão.", "substantivo feminino"),
    ("Cachopa", "Moça jovem ou menina do interior, muito usada no campo.", "substantivo feminino"),
    ("Mornidão", "Estado de algo que tá morno ou falta de ânimo pra fazer as coisas.", "substantivo feminino"),
    ("Pândega", "Farra grande, festa animada e barulhenta cheia de bagunça.", "substantivo feminino"),
    ("Quimera", "Sonho impossível, fantasia maluca ou monstro antigo inventado.", "substantivo feminino"),
    ("Vértice", "Ponto onde duas linhas se encontram formando uma ponta.", "substantivo masculino"),
    ("Trolha", "Peça usada por pedreiro pra passar cimento ou um sujeito bem chato.", "substantivo feminino / masculino"),
    ("Lúgubre", "Sombrio, muito triste ou que lembra enterro e assombração.", "adjetivo"),
    ("Chibata", "Vara fina de madeira ou chicote usado pra bater em animal.", "substantivo feminino"),
    ("Fuste", "A parte reta e comprida da coluna de um prédio antigo, entre a base e o topo.", "substantivo masculino"),
    ("Inóspito", "Lugar muito difícil de viver, vazio e sem nenhum conforto.", "adjetivo"),
    ("Jângal", "Mata bem fechada cheia de espinhos e bichos, tipo selva.", "substantivo masculino"),
    ("Nódoa", "Mancha difícil de sair na roupa ou coisa que estraga a fama de alguém.", "substantivo feminino"),
    ("Ostensório", "Peça de metal dourada usada na igreja católica para expor a hóstia sagrada.", "substantivo masculino"),
    ("Rincão", "Lugar bem afastado, escondido no interior ou no fim do mundo.", "substantivo masculino"),
    ("Séquito", "Grupo de pessoas que acompanham alguém importante por onde ele vai.", "substantivo masculino"),
    ("Urdir", "Planejar em segredo uma intriga ou ir tecendo fios no tear.", "verbo transitivo"),
    ("Xarope", "Pessoa muito chata que não sai do pé, além do remédio doce pra tosse.", "substantivo masculino / adjetivo"),
    ("Dádiva", "Presente valioso, favor ou graça recebida sem precisar pagar.", "substantivo feminino"),
    ("Escarpa", "Encosta muito inclinada e quase reta de um morro ou montanha.", "substantivo feminino"),
    ("Geringonça", "Aparelho esquisito, malfeito ou improvisado que quase ninguém entende como funciona.", "substantivo feminino"),
    ("Híbrido", "Mistura de duas coisas ou espécies diferentes numa só.", "adjetivo / substantivo"),
    ("Ígneo", "Que é feito de fogo, tem a cor dele ou se formou com muito calor.", "adjetivo"),
    ("Jazigo", "Túmulo construído em cemitério onde enterra mais de uma pessoa da família.", "substantivo masculino"),
    ("Lacônico", "Pessoa ou resposta muito curta, seca e com poucas palavras.", "adjetivo"),
    ("Madrasta", "Esposa do pai em relação aos filhos que ele já tinha antes.", "substantivo feminino"),
    ("Náufrago", "Pessoa que sobreviveu ao afundamento de um barco no mar.", "substantivo / adjetivo"),
    ("Opulência", "Riqueza exagerada, muito luxo e fartura de bens materiais.", "substantivo feminino"),
    ("Paliativo", "Solução provisória que só alivia o problema sem resolver de verdade.", "substantivo masculino / adjetivo"),
    ("Quilate", "Medida usada pra dizer o peso de pedras preciosas ou a pureza do ouro.", "substantivo masculino"),
    ("Refúgio", "Lugar seguro onde a pessoa se esconde pra fugir de perigo.", "substantivo masculino"),
    ("Sarcófago", "Caixão grande e enfeitado feito de pedra onde colocavam mortos importantes.", "substantivo masculino"),
    ("Tácito", "Que não precisa ser falado porque todo mundo já entendeu o combinado.", "adjetivo"),
    ("Utopia", "Plano ou sociedade perfeita que parece impossível de existir na pratica.", "substantivo feminino"),
    ("Vagão", "Cada parte separada de um trem que leva passageiros ou carga.", "substantivo masculino"),
    ("Ziguezague", "Caminho torto q vai e volta fazendo curvas seguidas pra esquerda e direita.", "substantivo masculino"),
    ("Cangote", "A parte de trás do pescoço, bem embaixo da cabeça.", "substantivo masculino"),
    ("Desvario", "Ato de loucura, perda de controle ou atitude sem nenhum juízo.", "substantivo masculino"),
    ("Entulho", "Restos de tijolo, cimento e madeira que sobram depois de uma obra.", "substantivo masculino"),
    ("Fidalgo", "Pessoa de família nobre e rica antigamente ou alguém muito educado.", "substantivo masculino"),
    ("Garrancho", "Letra muito feia e difícil de ler que parece rabisco de criança.", "substantivo masculino"),
    ("Hediondo", "Horrível, nojento ou crime muito cruel que causa revolta.", "adjetivo"),
    ("Impasse", "Situação complicada onde ninguém chega a um acordo e tudo fica parado.", "substantivo masculino"),
    ("Jargão", "Linguagem cheia de palavras próprias usada só por um grupo ou profissão.", "substantivo masculino"),
    ("Látego", "Chicote de couro fino usado pra tocar cavalo ou castigar antigamente.", "substantivo masculino"),
    ("Mausoléu", "Monumento grande e bonito construído em cima de um túmulo.", "substantivo masculino"),
    ("Neblina", "Nuvem bem baixa perto do chão q deixa tudo meio embaçado.", "substantivo feminino"),
    ("Obelisco", "Monumento alto e fino de pedra com a ponta em forma de pirâmide.", "substantivo masculino"),
    ("Pátina", "Camada esverdeada ou escura que aparece no metal velho com o tempo.", "substantivo feminino"),
    ("Recalcitrante", "Pessoa muito teimosa que insiste no erro mesmo depois de levar bronca.", "adjetivo"),
    ("Garrida", "Voz muito fina e gritante ou mulher que gosta de se enfeitar demais.", "adjetivo / substantivo"),
    ("Sorumbático", "Pessoa quieta, cabisbaixa, sempre com cara de triste e fechada.", "adjetivo"),
    ("Farnizim", "Ataque de raiva besta ou irritação fora de hora.", "substantivo masculino"),
    ("Truculento", "Pessoa bruta, agressiva e que resolve tudo na grosseria.", "adjetivo"),
    ("Pujança", "Força muito grande, vigor físico ou grande poder econômico.", "substantivo feminino"),
    ("Quixotesco", "Quem vive sonhando com ideais impossíveis ou lutando por causas perdidas.", "adjetivo"),
    ("Morbidez", "Tendência pra pensar em coisas tristes, doença ou morte.", "substantivo feminino"),
    ("Nefasto", "Que só traz desgraça, azar ou consequências muito ruins.", "adjetivo"),
    ("Vaticínio", "Previsão do futuro, profecia ou palpite de algo que vai acontecer.", "substantivo masculino"),
    ("Exíguo", "Muito pequeno, apertado ou em quantidade quase insuficiente.", "adjetivo"),
    ("Lascivo", "Pessoa muito voltada pros prazeres carnais ou olhar cheio de malícia.", "adjetivo"),
    ("Peremptório", "Decisão final que não aceita desculpa nem mudança depois.", "adjetivo"),
    ("Chafaris", "Pequena fonte de água antiga em praça pública (mesmo que chafariz).", "substantivo masculino"),
    ("Inglório", "Esforço grande que não trouxe nenhuma fama, vitória ou reconhecimento.", "adjetivo"),
    ("Jocoso", "Que tem um jeito engraçado, divertido ou meio debochado.", "adjetivo"),
    ("Obnubilado", "Que ficou com a mente confusa, sem pensar direito ou com a visão embaçada.", "adjetivo"),
    ("Paradoxo", "Ideia que parece sem sentido ou contraditória, mas que faz sentido no fundo.", "substantivo masculino"),
    ("Rancoroso", "Pessoa q guarda mágoa e raiva por muito tempo sem perdoar.", "adjetivo"),
    ("Solerte", "Indivíduo ardiloso, astuto e dissimulado que age na surdina para obter vantagem.", "adjetivo"),
    ("Taciturno", "Pessoa muito calada, quieta e de poucas palavras.", "adjetivo"),
    ("Ufanista", "Quem exagera no orgulho do próprio país ou cidade, achando tudo perfeito.", "adjetivo / substantivo"),
    ("Venal", "Pessoa corrupta que se vende fácil por dinheiro ou favor.", "adjetivo"),
    ("Zombeteiro", "Que vive rindo, tirando sarro ou fazendo piada dos outros.", "adjetivo"),
    ("Cabal", "Completo, perfeito ou feito com total certeza.", "adjetivo"),
    ("Dissonante", "Som desafinado ou ideia que não combina com o resto.", "adjetivo"),
    ("Estridente", "Som muito agudo e alto q chega a incomodar o ouvido.", "adjetivo"),
    ("Furtivo", "Feito escondido, bem devagar e sem fazer barulho pra ninguém ver.", "adjetivo"),
    ("Grandiloquente", "Jeito de falar exagerado, cheio de palavra difícil só pra impressionar.", "adjetivo"),
    ("Hirsuto", "Cheio de pelo grosso e espetado ou pessoa descabelada.", "adjetivo"),
    ("Inane", "Coisa vazia, sem sentido, inútil ou boba demais.", "adjetivo"),
    ("Lúbrico", "Escorregadio ou pessoa muito ligada a desejos sensuais.", "adjetivo"),
    ("Magnânimo", "Pessoa de coração grande, generosa e que perdoa fácil.", "adjetivo"),
    ("Nítido", "Bem claro, fácil de enxergar ou entender sem nenhuma dúvida.", "adjetivo"),
    ("Ominoso", "Que traz um sinal ruim, presságio de tragédia ou perigo.", "adjetivo"),
    ("Pecuniário", "Relativo a dinheiro, pagamento ou multa financeira.", "adjetivo"),
    ("Querela", "Briga, discussão ou processo longo na justiça por causa de um desentendimento.", "substantivo feminino"),
    ("Recôndito", "Lugar bem escondido, afastado ou segredo guardado no fundo.", "adjetivo / substantivo"),
    ("Sapiência", "Sabedoria profunda, muito conhecimento acumulado com o tempo.", "substantivo feminino"),
    ("Temerário", "Arriscado demais, perigoso ou quem faz coisa sem medir o risco.", "adjetivo"),
    ("Ubíquo", "Que parece estar presente em todos os lugares ao mesmo tempo.", "adjetivo"),
    ("Vértigo", "Tontura forte com sensação de que tudo tá girando ou de cair do alto.", "substantivo masculino"),
    ("Austeridade", "Rigor excessivo, simplicidade e controle firme nos gastos.", "substantivo feminino"),
    ("Benevolente", "Pessoa bondosa, gentil e que sempre deseja o bem pros outros.", "adjetivo"),
    ("Circunspecto", "Pessoa séria, prudente e que pensa bem antes de falar qualquer coisa.", "adjetivo"),
    ("Diligente", "Trabalhador dedicado, cuidadoso e que faz tudo no prazo.", "adjetivo"),
    ("Efusivo", "Jeito muito animado e caloroso de demonstrar carinho ou alegria.", "adjetivo"),
    ("Fátuo", "Pessoa vaidosa, boba ou que se acha mais importante do que realmente é.", "adjetivo"),
    ("Gregário", "Que gosta de viver em grupo, andar com amigos e não ficar sozinho.", "adjetivo"),
    ("Idílico", "Paisagem ou momento muito bonito, calmo e que parece cena de filme.", "adjetivo"),
    ("Pérfido", "Traiçoeiro, falso e cruel que age pelas costas de quem confia nele.", "adjetivo"),
    ("Escárpio", "Declive acentuado e áspero na encosta de uma montanha ou morro.", "substantivo masculino"),
    ("Séquio", "Que tem muita sede ou vontade exagerada de beber alguma coisa.", "adjetivo"),
    ("Malsinar", "Criticar com maldade, difamar ou colocar defeito em tudo que os outros fazem.", "verbo transitivo"),
    ("Cacofonia", "Som estranho ou engraçado que sai quando duas palavras se juntam na frase.", "substantivo feminino"),
    ("Rábula", "Advogado sem formação oficial que defende causas antigamente por prática.", "substantivo masculino"),
    ("Frenético", "Muito agitado, acelerado e que parece não conseguir ficar parado um segundo.", "adjetivo"),
    ("Pustula", "Pequena bolha na pele cheia de pus causada por infecção.", "substantivo feminino"),
    ("Vituperar", "Xingar, ofender gravemente ou falar muito mal de alguém.", "verbo transitivo"),
    ("Núbio", "Natural da antiga Núbia ou relativo àquela região histórica da África.", "adjetivo / substantivo"),
    ("Túmido", "Inchado, estufado ou cheio demais de alguma coisa.", "adjetivo"),
    ("Zelota", "Pessoa fanática e exagerada na defesa de uma religião ou ideia política.", "substantivo masculino / feminino"),
    ("Hecatombe", "Grande tragédia com muitas mortes ou desastre enorme.", "substantivo feminino"),
    ("Garrular", "Falar demais, tagarelar sem parar ou o som contínuo dos passarinhos.", "verbo intransitivo"),
    ("Insidioso", "Que parece inofensivo, mas age na surdina para prejudicar ou trair.", "adjetivo"),
    ("Jactância", "Excesso de orgulho, mania de ficar se gabando o tempo todo.", "substantivo feminino"),
    ("Oprobrio", "Vergonha pública, humilhação grande ou mancha séria na honra de alguém.", "substantivo masculino"),
    ("Pálio", "Cobertura de pano presa em varas usada em procissões religiosas antigas.", "substantivo masculino"),
    ("Quirófano", "Sala especial de hospital equipada para fazer cirurgias.", "substantivo masculino"),
    ("Regurgitar", "Devolver pela boca comida ou líquido que já tava no estômago.", "verbo transitivo"),
    ("Sardônico", "Risada ou comentário cruel, irônico e cheio de deboche.", "adjetivo"),
    ("Tergiversar", "Ficar enrolando, dando desculpa e mudando de assunto pra não responder direto.", "verbo intransitivo"),
    ("Ubérrimo", "Terra muito fértil que dá muita colheita ou pessoa cheia de criatividade.", "adjetivo"),
    ("Vessar", "Ato de estragar, corromper ou agir de forma injusta com alguém.", "verbo transitivo"),
    ("Xilindró", "Cadeia, prisão ou lugar onde alguém fica trancado por castigo.", "substantivo masculino"),
    ("Borbulha", "Bolha pequena que sobe na superfície de um líquido quando ferve.", "substantivo feminino"),
    ("Chancela", "Assinatura ou carimbo oficial que aprova um documento.", "substantivo feminino"),
    ("Dissonar", "Fazer um som desafinado ou ter opinião totalmente diferente do grupo.", "verbo intransitivo"),
    ("Escora", "Pau ou barra usada pra segurar parede ou telhado que tá cedendo.", "substantivo feminino"),
    ("Gárrulo", "Pessoa que fala sem parar, fofoqueira ou barulhenta.", "adjetivo"),
    ("Hálito", "Cheiro que sai da boca quando a gente respira ou fala.", "substantivo masculino"),
    ("Ímprobo", "Que dá muito trabalho, cansativo demais ou pessoa desonesta.", "adjetivo"),
    ("Jubileu", "Festa comemorativa pelos 25 ou 50 anos de um casamento ou trabalho.", "substantivo masculino"),
    ("Mártir", "Pessoa que sofre ou morre defendendo sua fé ou uma causa.", "substantivo masculino / feminino"),
    ("Nefelibata", "Pessoa que vive distraída, sonhando acordada e com a cabeça nas nuvens.", "substantivo / adjetivo"),
    ("Obstar", "Atrapalhar, impedir ou colocar dificuldade no caminho de alguém.", "verbo transitivo"),
    ("Pecúlio", "Dinheiro guardado aos poucos numa poupança pra alguma emergência.", "substantivo masculino"),
    ("Quorum", "Quantidade mínima de pessoas presentes necessária para validar uma votação.", "substantivo masculino"),
    ("Rutilar", "Brilhar com muita força, cintilar ou soltar faíscas de luz.", "verbo intransitivo"),
    ("Sibilino", "Fala ou texto misterioso, difícil de entender e cheio de duplo sentido.", "adjetivo"),
    ("Tórpido", "Que tá meio adormecido, lento, sem reação ou com preguiça demais.", "adjetivo"),
    ("Ulular", "Soltar uivo longo e triste como o lobo ou o som forte do vento.", "verbo intransitivo"),
    ("Vagido", "Choro fininho e fraco de bebê recém-nascido.", "substantivo masculino"),
    ("Ziguezaguear", "Andar ou dirigir fazendo curvas seguidas pra um lado e pro outro.", "verbo intransitivo"),
    ("Aboletar", "Se instalar num lugar de qualquer jeito sem pedir licença.", "verbo pronominal"),
    ("Balbucio", "Fala enrolada, quase sem entender, de quem tá gaguejando ou aprendendo a falar.", "substantivo masculino"),
    ("Catarro", "Secreção grossa que aparece no nariz ou na garganta quando tá resfriado.", "substantivo masculino"),
    ("Gazueta", "Pequena moeda antiga de pouquíssimo valor ou dinheiro trocado.", "substantivo feminino"),
    ("Súcia", "Bando de pessoas mal-intencionadas ou grupo que gosta de fazer bagunça.", "substantivo feminino"),
    ("Abjuvência", "Ajuda ou apoio inesperado dado a alguém em uma situação difícil.", "substantivo feminino"),
    ("Cacófago", "Que come coisas podres ou sujas (usado também em sentido figurado).", "adjetivo / substantivo"),
    ("Chavão", "Frase batida demais que todo mundo repete sem pensar.", "substantivo masculino"),
    ("Escafeder-se", "Fugir bem rápido, sumir de repente pra não ser pego.", "verbo pronominal"),
    ("Urticária", "Reação alérgica na pele que deixa tudo vermelho e coçando demais.", "substantivo feminino"),
    ("Lútea", "Que tem cor amarelada ou alaranjada, parecida com gema de ovo.", "adjetivo"),
    ("Abominar", "Odiar muito, ter nojo ou rejeição forte por alguma coisa.", "verbo transitivo"),
    ("Cânone", "Conjunto de regras oficiais, obras consideradas clássicas ou normas de uma instituição.", "substantivo masculino"),
    ("Diletante", "Quem faz alguma arte ou estudo só por hobby, sem ser profissional.", "substantivo / adjetivo"),
    ("Esdrúxulo", "Coisa esquisita, fora do comum ou muito sem noção.", "adjetivo"),
    ("Fátua", "Pessoa vaidosa demais, fútil ou que se acha melhor q os outros.", "adjetivo"),
    ("Jaez", "Tipo, jeito ou qualidade de uma pessoa ou coisa (quase sempre no sentido ruim).", "substantivo masculino"),
    ("Lépido", "Pessoa ágil, animada, rápida nos movimentos e cheia de disposição.", "adjetivo"),
    ("Núbil", "Pessoa jovem que já atingiu a idade de se casar segundo costumes antigos.", "adjetivo"),
    ("Opíparo", "Banquete ou refeição muito farta, cheia de comida boa e cara.", "adjetivo"),
    ("Balofo", "Inchado demais, flácido ou pessoa que se acha mais importante do que é.", "adjetivo"),
    ("Acafajestado", "Pessoa que se comporta como cafajeste, malandro ou sem caráter.", "adjetivo"),
    ("Adiposo", "Que tem muita gordura acumulada no corpo.", "adjetivo"),
    ("Alambicado", "Jeito de falar complicado demais, cheio de enfeite e difícil de entender.", "adjetivo"),
    ("Alcaide", "Autoridade antiga que governava um castelo ou uma vila.", "substantivo masculino"),
    ("Alcouce", "Lugar sujo, mal frequentado ou casa de prostituição antiga.", "substantivo masculino"),
    ("Amarfalhar", "Amassar com força ou apertar de qualquer jeito até ficar todo torto.", "verbo transitivo"),
    ("Anóxia", "Falta total de oxigênio num tecido do corpo ou num ambiente.", "substantivo feminino"),
    ("Aquiescer", "Concordar com algo, aceitar uma ideia ou pedido sem reclamar.", "verbo intransitivo"),
    ("Arrenegar", "Ficar muito irritado, praguejar ou desistir de vez de uma crença.", "verbo intransitivo / transitivo"),
    ("Ataraxia", "Estado de paz de espírito total, sem nenhuma preocupação ou perturbação.", "substantivo feminino"),
    ("Ateroma", "Placa de gordura que gruda por dentro das artérias do corpo.", "substantivo masculino"),
    ("Avuncular", "Que é próprio de tio ou lembra o jeito protetor e conselheiro de um tio.", "adjetivo"),
    ("Azinhavre", "Camada esverdeada que aparece no cobre ou bronze com o tempo.", "substantivo masculino"),
    ("Bacamartada", "Tiro dado com bacamarte ou pancada muito forte e barulhenta.", "substantivo feminino"),
    ("Badulaque", "Coisa barata, enfeite sem valor ou bugiganga qualquer.", "substantivo masculino"),
    ("Basbaco", "Pessoa muito boba, ingênua e fácil de enganar.", "substantivo masculino"),
    ("Borzeguim", "Bota antiga de couro macio q ia até o meio da canela.", "substantivo masculino"),
    ("Bravata", "Ameaça exagerada ou conversa de quem se acha valente demais.", "substantivo feminino"),
    ("Calaceiro", "Cara preguiçoso, vagabundo ou que vive fazendo hora no trabalho.", "adjetivo / substantivo"),
    ("Calhorda", "Pessoa ruim, desonesta e sem vergonha nenhuma.", "substantivo masculino / feminino"),
    ("Capcioso", "Pergunta ou argumento cheio de armadilha pra enganar quem responde.", "adjetivo"),
    ("Carunchoso", "Madeira velha cheia de furo de cupim ou caruncho.", "adjetivo"),
    ("Catrefa", "Bando de gente desocupada ou grupo de pessoas mal-intencionadas.", "substantivo feminino"),
    ("Cerne", "A parte mais funda e dura da madeira ou o ponto principal de um assunto.", "substantivo masculino"),
    ("Chafurdo", "Lugar cheio de lama e sujeira ou situação muito vergonhosa.", "substantivo masculino"),
    ("Chambão", "Pessoa desajeitada, grosseira ou que faz as coisas de qualquer jeito.", "adjetivo / substantivo"),
    ("Chulo", "Linguagem muito baixa, cheia de palavrão e sem nenhuma educação.", "adjetivo"),
    ("Colérico", "Que fica com raiva muito fácil e explode por qualquer coisa.", "adjetivo"),
    ("Comedido", "Pessoa equilibrada, educada e que não exagera em nada.", "adjetivo"),
    ("Concupiscente", "Que tem desejo exagerado pelos prazeres do corpo.", "adjetivo"),
    ("Contumaz", "Pessoa teimosa que insiste no erro ou num hábito ruim.", "adjetivo"),
    ("Corcova", "Calombo nas costas de alguém ou de um animal, tipo corcunda.", "substantivo feminino"),
    ("Craso", "Erro muito grosso, absurdo e impossível de desculpar.", "adjetivo"),
    ("Crestado", "Queimado de leve pelo sol forte ou pelo calor do fogo.", "adjetivo"),
    ("Dândi", "Homem muito vaidoso que se veste de forma elegante e exagerada.", "substantivo masculino"),
    ("Decrépito", "Muito velho, fraco e acabando aos poucos por causa da idade.", "adjetivo"),
    ("Derrelição", "Ato de abandonar totalmente alguém ou deixar uma coisa largada ao acaso.", "substantivo feminino"),
    ("Despotismo", "Governo ou atitude de quem manda com força absoluta e sem aceitar opinião.", "substantivo masculino"),
    ("Diáfano", "Tão fino e transparente que a luz passa quase toda por ele.", "adjetivo"),
    ("Dicacidade", "Habilidade de fazer comentário irônico, esperto ou zombar com estilo.", "substantivo feminino"),
    ("Díscolo", "Pessoa rebelde, indisciplinada ou difícil de conviver em grupo.", "adjetivo"),
    ("Ebulição", "Quando um líquido ferve e borbulha ou uma multidão fica muito agitada.", "substantivo feminino"),
    ("Ecúmeno", "Parte do planeta Terra onde dá pra morar e viver normalmente.", "substantivo masculino"),
    ("Efêmero", "Que dura muito pouco tempo, coisa passageira que logo acaba.", "adjetivo"),
    ("Elucubração", "Pensamento fundo demais, teoria complicada ou ideia viajada.", "substantivo feminino"),
    ("Emascular", "Tirar a força, a coragem ou o vigor de alguém ou de uma obra.", "verbo transitivo"),
    ("Emborcar", "Virar um copo ou panela de boca pra baixo até derramar tudo.", "verbo transitivo"),
    ("Enevoar", "Cobrir de neblina ou deixar a vista e o pensamento meio embaçados.", "verbo transitivo"),
    ("Entrópico", "Que tende à desordem, à bagunça ou ao desgaste com o tempo.", "adjetivo"),
    ("Epigrama", "Poeminha curto e irônico que geralmente faz uma crítica engraçada.", "substantivo masculino"),
    ("Equívoco", "Erro de interpretação, engano bobo ou confusão sem querer.", "substantivo masculino"),
    ("Eremita", "Pessoa que resolve viver sozinha e isolada bem longe da cidade.", "substantivo masculino / feminino"),
    ("Esconsa", "Coisa torta, inclinada ou escondida num cantinho fora de vista.", "adjetivo")
]

# Estado do jogo
jogadores = {}  # {sid: {"nome": str, "pontos": int, "pronto": bool, "encerrar": bool}}
pontos_salvos_partida = {}  # {nome_lower: {"nome": str, "pontos": int, "partida_id": str}}

estado_jogo = {
    "fase": "LOBBY",  # LOBBY, ESCREVER, VOTAR, RESULTADO, FIM_DE_JOGO
    "partida_id": None,         # ID único da partida atual para evitar herança de pontos
    "rodada": 0,
    "limite_rodadas": 12,       # 12 (rápida), 16 (intermediária) ou 25 (completa)
    "palavra_atual": None,
    "palavras_restantes": [],   # fila embaralhada para não repetir até acabar todas
    "respostas": {},            # {sid: texto_formatado}
    "votos": {},                # {sid: letra}
    "opcoes_embaralhadas": [],
    "historico_pontos": [],     # [{"seq": int, "sid": str, "nome": str, "pontos": int, "motivo": str}]
    "evento_seq": 0,
    "tempo_restante": 0,
    "timer_id": 0,
    "contagem_id": 0,
    "contagem_texto": ""
}

def sortear_proxima_palavra():
    """Garante que nenhuma palavra repita até que todo o arsenal seja usado."""
    if not estado_jogo["palavras_restantes"]:
        nova_fila = list(palavras)
        random.shuffle(nova_fila)
        if len(nova_fila) > 1 and estado_jogo["palavra_atual"] == nova_fila[-1]:
            nova_fila[0], nova_fila[-1] = nova_fila[-1], nova_fila[0]
        estado_jogo["palavras_restantes"] = nova_fila
    return estado_jogo["palavras_restantes"].pop()

def formatar_resposta(texto):
    texto = texto.strip()
    if not texto:
        return ""
    texto = texto[0].upper() + texto[1:]
    if not texto.endswith((".", "!", "?")):
        texto += "."
    return texto

def votos_necessarios_validar(total_jogadores):
    if total_jogadores <= 2:
        return total_jogadores
    return math.ceil(total_jogadores / 2)

def registrar_ganho_ponto(sid, pontos, motivo):
    if sid not in jogadores:
        return
    jogadores[sid]["pontos"] += pontos
    estado_jogo["evento_seq"] += 1
    estado_jogo["historico_pontos"].append({
        "seq": estado_jogo["evento_seq"],
        "sid": sid,
        "nome": jogadores[sid]["nome"],
        "pontos": pontos,
        "motivo": motivo
    })

def respostas_validas():
    """Retorna apenas respostas de jogadores que estão atualmente conectados."""
    return {sid: txt for sid, txt in estado_jogo["respostas"].items() if sid in jogadores}

def votos_validos():
    """Retorna apenas votos de jogadores que estão atualmente conectados."""
    return {sid: letra for sid, letra in estado_jogo["votos"].items() if sid in jogadores}

# --- CONTAGEM REGRESSIVA (5s NO LOBBY, 3s ENTRE RODADAS) ---
def cancelar_contagem():
    estado_jogo["contagem_id"] += 1
    estado_jogo["contagem_texto"] = ""

def verificar_todos_prontos():
    if estado_jogo["fase"] not in ("LOBBY", "RESULTADO"):
        return
    if len(jogadores) > 0 and all(j.get("pronto", False) for j in jogadores.values()):
        # Se já atingiu o limite de rodadas, vai direto para o pódio final
        if estado_jogo["fase"] == "RESULTADO" and estado_jogo["rodada"] >= estado_jogo["limite_rodadas"]:
            cancelar_contagem()
            estado_jogo["timer_id"] += 1
            estado_jogo["fase"] = "FIM_DE_JOGO"
            pontos_salvos_partida.clear()  # Limpa pontos salvos ao finalizar a partida
            for j in jogadores.values():
                j["pronto"] = False
                j["encerrar"] = False
            emit_estado()
        else:
            segundos = 5 if estado_jogo["fase"] == "LOBBY" else 3
            iniciar_contagem(segundos)
    else:
        cancelar_contagem()
        emit_estado()

def verificar_todos_encerrar():
    if estado_jogo["fase"] != "RESULTADO":
        return
    if len(jogadores) > 0 and all(j.get("encerrar", False) for j in jogadores.values()):
        cancelar_contagem()
        estado_jogo["timer_id"] += 1
        estado_jogo["fase"] = "FIM_DE_JOGO"
        pontos_salvos_partida.clear()  # Limpa pontos salvos ao encerrar a partida
        for j in jogadores.values():
            j["pronto"] = False
            j["encerrar"] = False
    emit_estado()

def iniciar_contagem(segundos):
    estado_jogo["contagem_id"] += 1
    meu_id = estado_jogo["contagem_id"]

    def contagem():
        with app.app_context():
            for num in range(segundos, 0, -1):
                if estado_jogo["contagem_id"] != meu_id:
                    return
                estado_jogo["contagem_texto"] = str(num)
                emit_estado()
                socketio.sleep(1)

            if estado_jogo["contagem_id"] != meu_id:
                return
            estado_jogo["contagem_texto"] = "Começando..."
            emit_estado()
            socketio.sleep(1)

            if estado_jogo["contagem_id"] == meu_id:
                estado_jogo["contagem_texto"] = ""
                iniciar_rodada_interna()

    socketio.start_background_task(contagem)

# --- SISTEMA DE TIMER DAS FASES (90s = 1m30s) ---
def iniciar_timer(segundos, proxima_acao):
    estado_jogo["timer_id"] += 1
    meu_timer_id = estado_jogo["timer_id"]
    estado_jogo["tempo_restante"] = segundos

    def contagem():
        with app.app_context():
            while estado_jogo["tempo_restante"] > 0:
                if estado_jogo["timer_id"] != meu_timer_id:
                    return
                socketio.emit("atualizar_timer", {"tempo": estado_jogo["tempo_restante"], "total": segundos})
                socketio.sleep(1)
                estado_jogo["tempo_restante"] -= 1

            if estado_jogo["timer_id"] == meu_timer_id:
                proxima_acao()

    socketio.start_background_task(contagem)

def iniciar_rodada_interna():
    if not jogadores:
        return
    cancelar_contagem()

    # Se está saindo do LOBBY (nova partida), gera um novo ID e limpa qualquer pontuação salva antiga
    if estado_jogo["fase"] == "LOBBY" or estado_jogo["rodada"] == 0:
        estado_jogo["partida_id"] = str(uuid.uuid4())
        pontos_salvos_partida.clear()

    estado_jogo["rodada"] += 1
    estado_jogo["palavra_atual"] = sortear_proxima_palavra()
    estado_jogo["respostas"] = {}
    estado_jogo["votos"] = {}
    estado_jogo["opcoes_embaralhadas"] = []
    estado_jogo["historico_pontos"] = []
    for j in jogadores.values():
        j["pronto"] = False
        j["encerrar"] = False
    estado_jogo["fase"] = "ESCREVER"
    emit_estado()
    iniciar_timer(90, avancar_para_votacao)

def avancar_para_votacao():
    if estado_jogo["fase"] != "ESCREVER":
        return
    estado_jogo["fase"] = "VOTAR"
    palavra, definicao, classe = estado_jogo["palavra_atual"]

    # Usa apenas respostas de jogadores conectados (evita duplicatas de quem caiu)
    resp_validas = respostas_validas()
    estado_jogo["respostas"] = resp_validas

    opcoes = [{"texto": formatar_resposta(definicao), "autor_sid": "OFICIAL", "validado": False, "validacoes": set()}]
    for sid, texto in resp_validas.items():
        opcoes.append({
            "texto": formatar_resposta(texto),
            "autor_sid": sid,
            "validado": False,
            "validacoes": set()
        })

    random.shuffle(opcoes)
    letras = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K"]
    estado_jogo["opcoes_embaralhadas"] = [
        {
            "id": letras[i],
            "texto": op["texto"],
            "autor_sid": op["autor_sid"],
            "validado": False,
            "validacoes": set()
        }
        for i, op in enumerate(opcoes)
    ]

    estado_jogo["votos"] = {}
    emit_estado()
    iniciar_timer(90, avancar_para_resultado)

def avancar_para_resultado():
    if estado_jogo["fase"] != "VOTAR":
        return
    estado_jogo["fase"] = "RESULTADO"
    estado_jogo["timer_id"] += 1
    cancelar_contagem()

    for j in jogadores.values():
        j["pronto"] = False
        j["encerrar"] = False

    v_validos = votos_validos()
    estado_jogo["votos"] = v_validos

    for sid_votante, letra_escolhida in v_validos.items():
        opcao = next((o for o in estado_jogo["opcoes_embaralhadas"] if o["id"] == letra_escolhida), None)
        if not opcao:
            continue
        nome_votante = jogadores.get(sid_votante, {}).get("nome", "?")
        if opcao["autor_sid"] == "OFICIAL":
            registrar_ganho_ponto(sid_votante, 1, "Acertou a resposta verdadeira")
        else:
            autor = opcao["autor_sid"]
            if autor != sid_votante:
                registrar_ganho_ponto(autor, 1, f"Enganou {nome_votante} com o blefe")

    emit_estado()

def emit_estado():
    palavra_dados = None
    if estado_jogo["palavra_atual"]:
        p, d, c = estado_jogo["palavra_atual"]
        palavra_dados = {"palavra": p, "classe": c}
        if estado_jogo["fase"] == "RESULTADO":
            palavra_dados["definicao"] = d

    total_jogadores = len(jogadores)
    total_prontos = sum(1 for j in jogadores.values() if j.get("pronto", False))
    total_encerrar = sum(1 for j in jogadores.values() if j.get("encerrar", False))
    meta_validar = votos_necessarios_validar(total_jogadores)

    v_validos = votos_validos()
    r_validas = respostas_validas()

    votos_por_opcao = {}
    if estado_jogo["fase"] == "RESULTADO":
        for sid_v, letra in v_validos.items():
            nome_v = jogadores.get(sid_v, {}).get("nome", "?")
            votos_por_opcao.setdefault(letra, []).append(nome_v)

    ranking = sorted(
        [{"sid": sid, "nome": j["nome"], "pontos": j["pontos"]} for sid, j in jogadores.items()],
        key=lambda x: (-x["pontos"], x["nome"].lower())
    )

    socketio.emit("estado_jogo", {
        "fase": estado_jogo["fase"],
        "rodada": estado_jogo["rodada"],
        "limite_rodadas": estado_jogo["limite_rodadas"],
        "palavra": palavra_dados,
        "contagem_texto": estado_jogo["contagem_texto"],
        "meta_validar": meta_validar,
        "historico_pontos": estado_jogo["historico_pontos"] if estado_jogo["fase"] == "RESULTADO" else [],
        "ranking": ranking if estado_jogo["fase"] == "FIM_DE_JOGO" else [],
        "opcoes": [
            {
                "id": o["id"],
                "texto": o["texto"],
                "autor_sid": o["autor_sid"],
                "validado": o.get("validado", False),
                "validacoes": list(o.get("validacoes", set())),
                "votantes": votos_por_opcao.get(o["id"], []),
                "autor": (
                    "VERDADEIRA"
                    if o["autor_sid"] == "OFICIAL"
                    else f"FALSA DE {jogadores.get(o['autor_sid'], {}).get('nome', '?').upper()}"
                ) if estado_jogo["fase"] == "RESULTADO" else None
            }
            for o in estado_jogo["opcoes_embaralhadas"]
        ],
        "jogadores": [
            {
                "sid": sid,
                "nome": j["nome"],
                "pontos": j["pontos"],
                "pronto": j.get("pronto", False),
                "encerrar": j.get("encerrar", False),
                "respondeu": sid in r_validas,
                "votou": sid in v_validos
            }
            for sid, j in jogadores.items()
        ],
        "total_jogadores": total_jogadores,
        "total_prontos": total_prontos,
        "total_encerrar": total_encerrar,
        "total_respostas": len(r_validas),
        "total_votos": len(v_validos)
    })

@app.route("/")
def index():
    return render_template("index.html")

@socketio.on("entrar")
def on_entrar(data):
    nome = data.get("nome", "").strip()
    if not nome:
        return

    chave_nome = nome.lower()
    pontos_iniciais = 0

    # Verifica se o jogador caiu na MESMA partida que ainda está rolando
    if estado_jogo["fase"] in ("ESCREVER", "VOTAR", "RESULTADO") and estado_jogo["partida_id"]:
        registro_salvo = pontos_salvos_partida.get(chave_nome)
        ja_online = any(j["nome"].strip().lower() == chave_nome for j in jogadores.values())
        if registro_salvo and registro_salvo["partida_id"] == estado_jogo["partida_id"] and not ja_online:
            pontos_iniciais = registro_salvo["pontos"]
            del pontos_salvos_partida[chave_nome]

    jogadores[request.sid] = {
        "nome": nome,
        "pontos": pontos_iniciais,
        "pronto": False,
        "encerrar": False
    }

    if estado_jogo["fase"] in ("LOBBY", "RESULTADO"):
        cancelar_contagem()
    emit_estado()

@socketio.on("definir_limite_rodadas")
def on_definir_limite_rodadas(data):
    if estado_jogo["fase"] != "LOBBY":
        return
    limite = data.get("limite")
    if limite in (12, 16, 25):
        estado_jogo["limite_rodadas"] = limite
        emit_estado()

@socketio.on("toggle_pronto")
def on_toggle_pronto():
    if request.sid not in jogadores:
        return
    if estado_jogo["fase"] not in ("LOBBY", "RESULTADO"):
        return

    novo_estado = not jogadores[request.sid].get("pronto", False)
    jogadores[request.sid]["pronto"] = novo_estado
    if novo_estado:
        jogadores[request.sid]["encerrar"] = False
    verificar_todos_prontos()

@socketio.on("toggle_encerrar")
def on_toggle_encerrar():
    if request.sid not in jogadores:
        return
    if estado_jogo["fase"] != "RESULTADO":
        return

    novo_estado = not jogadores[request.sid].get("encerrar", False)
    jogadores[request.sid]["encerrar"] = novo_estado
    if novo_estado:
        jogadores[request.sid]["pronto"] = False
        cancelar_contagem()
    verificar_todos_encerrar()

@socketio.on("nova_partida")
def on_nova_partida():
    if estado_jogo["fase"] != "FIM_DE_JOGO":
        return
    cancelar_contagem()
    estado_jogo["timer_id"] += 1
    estado_jogo["fase"] = "LOBBY"
    estado_jogo["partida_id"] = None
    estado_jogo["rodada"] = 0
    estado_jogo["palavra_atual"] = None
    estado_jogo["respostas"] = {}
    estado_jogo["votos"] = {}
    estado_jogo["opcoes_embaralhadas"] = []
    estado_jogo["historico_pontos"] = []
    pontos_salvos_partida.clear()
    for j in jogadores.values():
        j["pontos"] = 0
        j["pronto"] = False
        j["encerrar"] = False
    emit_estado()

@socketio.on("enviar_resposta")
def on_enviar_resposta(data):
    if estado_jogo["fase"] != "ESCREVER":
        return
    if request.sid not in jogadores or request.sid in estado_jogo["respostas"]:
        return
    texto = formatar_resposta(data.get("texto", ""))
    if not texto:
        return
    estado_jogo["respostas"][request.sid] = texto
    emit_estado()

    # Avança SOMENTE se todos os jogadores atualmente conectados já responderam
    if jogadores and len(respostas_validas()) >= len(jogadores):
        avancar_para_votacao()

@socketio.on("enviar_voto")
def on_enviar_voto(data):
    if estado_jogo["fase"] != "VOTAR":
        return
    if request.sid not in jogadores or request.sid in estado_jogo["votos"]:
        return
    letra = data.get("id")
    if not letra:
        return
    opcao = next((o for o in estado_jogo["opcoes_embaralhadas"] if o["id"] == letra), None)
    if not opcao:
        return
    if opcao["autor_sid"] == request.sid:
        socketio.emit("erro_voto", {"msg": "Você não pode votar na sua opção!"}, to=request.sid)
        return

    estado_jogo["votos"][request.sid] = letra
    emit_estado()

    # Avança SOMENTE se todos os jogadores atualmente conectados já votaram
    if jogadores and len(votos_validos()) >= len(jogadores):
        avancar_para_resultado()

@socketio.on("toggle_validar")
def on_toggle_validar(data):
    if estado_jogo["fase"] != "RESULTADO":
        return
    if request.sid not in jogadores:
        return

    letra = data.get("id")
    opcao = next((o for o in estado_jogo["opcoes_embaralhadas"] if o["id"] == letra), None)
    if not opcao or opcao["autor_sid"] == "OFICIAL" or opcao.get("validado"):
        return

    total_jog = len(jogadores)
    if total_jog >= 3 and request.sid == opcao["autor_sid"]:
        return

    validacoes = opcao.setdefault("validacoes", set())
    if request.sid in validacoes:
        validacoes.remove(request.sid)
    else:
        validacoes.add(request.sid)

    meta = votos_necessarios_validar(total_jog)
    if len(validacoes) >= meta:
        opcao["validado"] = True
        autor_sid = opcao["autor_sid"]
        registrar_ganho_ponto(autor_sid, 5, "Acertou o significado (validado pelos jogadores)")

    emit_estado()

@socketio.on("disconnect")
def on_disconnect():
    jogador_saiu = jogadores.pop(request.sid, None)

    # Remove respostas/votos órfãos do sid que desconectou para não bugar a contagem nem duplicar frases
    estado_jogo["respostas"].pop(request.sid, None)
    estado_jogo["votos"].pop(request.sid, None)

    # Salva os pontos apenas se a partida ainda estiver em andamento
    if jogador_saiu and estado_jogo["fase"] in ("ESCREVER", "VOTAR", "RESULTADO") and estado_jogo["partida_id"]:
        chave_nome = jogador_saiu["nome"].strip().lower()
        pontos_salvos_partida[chave_nome] = {
            "nome": jogador_saiu["nome"],
            "pontos": jogador_saiu["pontos"],
            "partida_id": estado_jogo["partida_id"]
        }

    if estado_jogo["fase"] == "LOBBY":
        verificar_todos_prontos()
    elif estado_jogo["fase"] == "RESULTADO":
        verificar_todos_encerrar()
        if estado_jogo["fase"] == "RESULTADO":
            verificar_todos_prontos()
    else:
        emit_estado()

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)