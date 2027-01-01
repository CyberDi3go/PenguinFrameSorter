"""Palabras de verdad que están a una letra de otra que el programa conoce.

Ninguna se toma por una falta. Sacadas de los diccionarios de Debian `hunspell-es`
y `wamerican`, que no forman parte del programa. Real words one letter away from a
known one, so they are never treated as typos.
"""
REALES=frozenset("""
aback abajo aballes aballo abalones abano abarco abase abases abbe abbess abia abias aboard abobe abobes aboceto abofe abofes abrasando abrasandoos
abraso abrazadnos abrazado abrazados abrazandoos abrazandose abrazanos abres abri abridge abridges abridles abrio abrioles abrirles absides acaballo
acalle acalles acama acamada acamadas acamara acamaras acamas acame acames acampad acampara acamparas acampo acantilad acantilando acara acaras acares
acarro acartones acena acenas acerca acercas aceres aces achates achica achicas achico aciano acianos acid acidez acoche acoches acode acodes acollar
acollares acometa acometas acontar acopa acopas acorriendo acosa acosas acredites acredito acristales actea acteas acts acuarto acudio adame adames
adaptado adaptadora adapte adapted adelante adelantes ademad ademais ademan ademar ademase adentro adentros adonde adorada adoradas adorado adorados
adormida adormidas adormido adormidos adulces adurmiendo afield afirma afirmas aflores afondo afrente afrentes afrontes afuera afueras agata agatas
agente agentes agora agoras agoto agracia agracias agrande agrandes agrazando agrazo agrises agrupad agrupais agrupan agrupar agrupase agrupo aguad
aguais aguan aguar aguarda aguardada aguardadas aguardar aguardares aguardas aguase aguay aguda agudas aguja agujas aguza aguzas ahecha ahechas ahecho
ahija ahijas ahijo ahogar ahogares ahorca ahorcas ahorma ahormas ahorna ahornas ahorra ahorras aide aides airea aireas aired airee airees aireis airen
aireo airs aisla aislas ajara ajaras ajardines ajas ajora ajoras ajos ajunta ajuntas ajunto ajustes alado alados aladro aladros alas albo albos alego
aleli alelis aleo ales alfo alga algas algosa algoso alguno alia alias alicante alicantes alicateis alicaten aliento alientos alight alimentaos alis
aliso alisos alista alistas alla alley allies alluvia aloma alomas alto altos aludio alugar alum alunes alzo amando amanece amaneced amanecera
amanecereis amanecerse amanecieres amano amanos amara amaras amarillea amarilleas amarilleo amarilleos amartilla amartillas ameer ameme ameno amenos
amera ameras amia amias amiba amibas amibo amibos amigad amigais amigan amigar amigase aminando amino amono amonte amontes amos amover amueve amueves
anada anadas anatista anatistas ancha anchas anda andando andas andes ando anear aneares angosto angostos anguila anguilas anido aniebla anieblas anima
animadles animaos animarles animas animeis animen animese anina aninas anine anines anino anis anoche anochece anocheced anochecera anochecereis
anochecerse anochecieres anons anora anoras anota anotas anote ante anteater anted anther antiguar ants anublado anublados anuos aove aparar aparares
aparata aparatar aparatares aparatas aparatosa aparatoso apare apareced apareceis aparecer apareci aparecida aparecidas aparee apareen aparees apareja
aparejas aparezcais aparque aparques aparra aparrar aparrares aparras apartad apartadla apartadlas apartais apartan apartaos apartara apartareis
apartarla apartarlas apartarles apartarse apartase apartes apartida apartidas aparto apasta apastas apastes apear apeares apeles apella apellas aperes
apero apersona apersonas apersones apiles aplaca aplacas aplaces aplane aplanes aplano aplicate aploma aplomas aponer aponga apongas aposada aposadas
aposado aposados appeared applies apsides apto aptos apuesta apuestas apune apunes apunteis apunten apuntese aquellar aqueo arana aranas arbola
arboleis arbolo arca arcada arcadas arcado arcados arcar arcares arcas arch arches arcilla arcillas arco arcos arden ardio aren arenad arenais arenal
arenan arenar arenase arenca arencas arenga arengas aries arios arna arnas arnes arose arque arques arrea arreas arroces artes artillo arty asada
asadas asado asados asalir asaltando asar asares asca ascas asco ascos asean aseando asentada asentadas asentado asentados asia asias asida asido
asierra asierras asilla asimilar asimilares asir asire asis asnos asolo aspid aspides astillo astronoma astronomas astronomica astronomicas asura
asuras atable atables atardece atardeced atardecera atardecereis atardecerse atardecieres atas atele ateles atenemos atenga atengan atengas atengo
atenia atenias ateria aterias ates atienen atienes atipo atones atormenta atormentas atroz ature atures audito augusta augustest augusto aula aulas
aunas auricula automobiles autor avenga avengas avers avia avias avieja aviejas aviejo avies avino avio avista avistas axis ayas ayermes ayto azueles
azula azulea azuleas azulee azulees azuleis azulo babes baca bacas bache backboard backed backers bacteria bacterias bade bagres bajaos bajio bajios
bajon bakes balcon balcones baldon baldones bales balin balines balk balled ballets balo balso balsos banaos banca bancas bando bandos bani bank banks
bans banzo banzos baquees baques barbes barceo barceos bard bardo bards bare bared barest barges baro baros barres bars based baseis basen baser basest
bashes baso bass basses basso bassos baste bastes batearia batearias bates batidor batidores bats batter baudio baudios bazo bazos beached bead beagle
beagles beak bean beateria beaterias beating bebed bebeis beben bebia bebias bedside bedsides beef bees beet beeves bella bellas bello bellos benes
beoda beodas berrees berres biases bicycled bides bids bies bight biked biker bikers bile bilk billa billed billets billies billy bine binen bines bino
birded birdies birra birras bisen bisque biten blacked blackens blackest blancal blancor blanda blandas blando blandos blares blase blast blat blats
bleach bleaches bles blight bloat bloats blued bluer bluest blur blurs boar boarded boarders boast boasts boated boaters boato boatos boca bocas bocean
bocees boceo boches bodes bofa bofas bolas boll bolles booked bookies boom bootless boozes boquees borax borda bordar bordares bordas bordes boreas
borrad borrais borran borrara borrareis borrarla borrarlas borrarles borrarse borrase bosses bota botas botela botelas botes bottled boxea boxeas boxed
boxee boxees boxeos boxers braco bracos brad brain brazo brazos brea breach breaches breada breaded breado breakfasted brear breares breas breases bred
bregad brezad brice brices bride brides bridged brightens brightest brilles brios broad broca brocadillo brocas brook broom brow browned brownest
brownies brusca bruscas bucares bull bulles burgher buscad buscadme buscais buscan buscaos buscara buscareis buscarles buscarme buscarse buscase buyo
buyos cabal cabala cabalas caballeo caballon cabe cabele cabeles cabes cabia cabias cablea cablead cableando cableas cabled cablee cablees cableo cabra
cabras caca cacas cace cacee cacees caces cache caches caco cacos cacti cadge cadges cadres caed caeros caes cafetearia cafetearias cafetera cafeteras
cafre cafres caged cagey cague cagues caia caias caida caidas cajera cajeras caked calda caldas cale calendared calendarizo cales calked call callea
callead calleas callee callees calleis callen calleo caller callers callese calls calma calmara calmaras calmas camada camadas camarilla camarillas
cambais cambara cambaras cambiad cambiadla cambiadlas cambiais cambian cambiaos cambiar cambiarla cambiarlas cambiase cambija cambijas cambiza cambizas
came camina caminado caminados caminandose caminas camines camison camisones camon camones camp campa campada campadas campara camparas campas campeo
campera camperas camps cams canar canares canda candas cando cane canino caninos canned canos cansa cansas canse canses canta cantas cantes canto
cantos cants capeta capetas capo capos capturad capturais capturan capturar capturase captured captureis capturen caqui caquis carais carat carats
caray carba carbas carbs carca carcas carded cardeis cardo cardos care carear careares cared carees carena carenas carene carenes careo careos carero
careros carga cargado cargadora cargas caria carias caricaturad caricaturais caricaturan caricaturar caricaturase carine carines carleta carletas
carnet carnets caro caros carota carotas carpa carpas carpet carpets carps carra carras carrel carretea carretear carreteara carretearas carreteas
carreteria carrones carrot carrots cart cartea carteas cartees cartela carteo cartooned casad casada casadas casais casal casan casaos casar casase
casca cascad cascaos cascara cascaras cascas cased caseis casen casese cashes casia casias caso casos caspa caspas cast casta castas castled casts cata
catees caton catones catos cauda caudas causa causas cause causes cauto cautos caves cayeres caza cazas cease ceases ceba cebas ceca cecas cecee cecees
ceja cejas cella cellas cello cellos celo celos cenad cenais cenan cenar cenase cenero ceneros cenia cenias censa censas centre centres cera ceras
cercad cercais cercan cercar cercase cercea cerceas cercha cerchas cerda cerdas cerdito cerditos cerea cereas cereza cerezas cerna cernas certificad
certificador certificando certificaros cesta cestas cesto cestos chacal chacales chace chaces chafe chafes chaira chaired chal chala chalas chales
chama chamara chamaras chamas champing champo chant chanta chantas chantes chanto chapt char charge charged charlad charlais charlan charlar charlase
charlea charleas charola charolas charretera charreteras charro chars chart charter chascada chascadas chasco chascos chase chases chata chatea chateas
chatee chatees chato chaza chazas cheat cheep cheesed chicha chichas chick chickened chicks chid chides chile chiles chilla chillas chillon chillones
chimp chirp chisca chiscas chisco chiva chivas chivo chivos choca chocas chochez choco chocos choose chooses chop chopa chopas chorrea chorreas chose
choza chozas chugging chupes ciada ciadas ciando ciara ciaras ciase ciases cides cienes cierra cierras cilla cillas cimbre cimbres cine cines cintar
cintares cinto cintos circui circuir circuited circuitous cisme cismes cista cistas cites citing clama clamara clamaras clamas clamping clara claras
clase clases cliff clipeos clipt clise clises clitoral clod clods clop clops cloro cloros closed closer closest closet closets clothe clothed cloths
clouded cloudy coaches coarta coartas coas coasted coasters coat coats cocaina cocainas cocean cocee cocees coces cochea cocheas cochee cochees cocheo
cochina cochinas cocia cocian cocias cocinad cocinais cocinan cocinar cocinase coda codas codastes codea codeas codec codecs coded codee codees codeo
codeso codex codina codinas cods coed coeds coffer coffers cogete cohere coheres cojo cojos cola colar colares colas colche colches cold colecciona
coleccioneis colecciono colegi colegido colegidos colegimos colegis colla collared collates colmo colmos colpar combo combos comenta comentas comeos
comera comeras comet cometais cometan cometia cometias comets comi comia comias comica comicas comico comicos comidais comidan comides comiendoos
comiendose comio comoda comodas compas competa competas compo componen compos computado compute computed computes concejo concejos concerted concerteis
concerti concertos conches conciertes concretes conde condes condigo condole condoles conecto conectora coneo conic conics cono conos consejo consejos
conservad conservais conservan conservaos conservar conservase consolad consolais consolaos consolar consolase consoled consoleis consta constar
constares constas cont contact contactes contad contained containers contais contamines contara contareis contarles contarse contra contracted contraes
contralto contraltos contrasto contrates controlled convert convierto cookie coolies coos copad copais copan copar copase copea copeas copia copias
copla coplas copped copra cops copta coptas copule copules corche corches core corea corear coreares coreas cores cornejo cornejos corra corras corre
corread correais correan correar correase correra correras corres corriendoos corriendose corrigendo corrigendos corsa corsas cosais cosan cosca coscas
cosia cosias cosmic cosmos costad costais costal costar costars costase costea costeas costes costra costras costs cota cotas cotorrea cotorreas
couches counted counters countess counties county coupe coupes coupled couplet couplets coxa coxas crack cram cramping crane cranes crasa crasas crate
crates cread creais creak creaks creamed creamers creamy crean creara creareis crearles crearse crearte crease creaste created credited creditor
creditors creen creia creias crema cremas cremate cremates cresa cresas cress crest creta cretas crew crews crios crista croad crock cromo cromos
cropper crow crowded crowed crows cruenta cruentas crumple crumples cuaja cuajas cuantia cuantias cuantio cuarta cuartas cuartel cuarteles cuarteo
cuartones cuarzosa cuarzoso cubre cubres cucando cuelo cuentan cumplen cunado cunados cunando cunas cuneta cunetas cunos cunt cural curales
curando curato curatos curto custro cuyaes czars dadme dafter dams dane danes danos dantes dapple dapples dares darkens darkest darles darme debamos
dehesas dehesases deice deices deign delate delates dele deleites deleted demas dento depletes deport deported deporteis deporten deports derive
derives desaceres desasees desases descrito descritos desden dese desee desees deserta deserted deserteis deserters designa designed designeis
designers designo despacio despierto despiertos despume despumes destornillado desude desudes detrae detraes devise devises diagram diagrama diagramad
diagramais diagramase diagrame diagrames dices dick digs dill dink diplomad diplomais diploman diplomar diplomase diplomat diplomats disc discs diseco
disenso disensos dished dispositiva dispositivas diss disses disueno dive dives dixes documenta documentas documented documenteis doga dogas dogos
dolor dolores donad donee donees donor dons doradla doradlas doradlo doradlos dorador dorando dorara doraras doraros dores dormia dormias dormidor
dormios dormira dormiras dormiros doro dotada dotadas dotado dotados dots drain drakes drawling dries dril driles drilled drinkers drino drinos drivel
drivels driven drivers droll droned drove droves drown drunk drunks ducked dudo dukes dulce dunas duos duplicad duplicara duplicaras duplicares
duplicate duplicated duques durmiendoos durmiendose each eaglet eaglets ears eaten eaves ebano ebanos echa echarla echarlas echas echo echos eclipsed
eclipseis eclipsen edifico eery elating elect elected electric electrical elegante elegantes elegia elegias elegidla elegidlas elegidlo elegidlos
elegira elegiras elegiros eles elijes eliminad eliminais eliminan eliminar eliminase elipse elipses elites emana emanas emano emes encana encanan
encanas encantad encantais encantar encantase encanuta encanutan encanutas encentra encentras encero enchufeis enchufen encia encias encimad encimais
enciman encimar encimase encina encinas encisma encismas encontrad encontrara encontrareis encontrarles encontrarse encuentran endena endenar endenares
endenas enebro enebros enervo enganes enjero enjeros ensalmada ensalmadas ensalzada ensalzadas enseba ensebar ensebares ensebas ensenad ensenadme
ensenadmelas ensenais ensenamela ensenan ensenara ensenareis ensenarles ensenarme ensenarmelas ensenarse ensenase ensero ensnares ensuena ensuenas
entada entadas entado entados enter enterad enterais enteran enterar enterase enterca entercas enterco entere enteres enterro enters entire entras
entree entrees entreis entren entrese entries entry enture entures envera enveras envero enzima enzimas eones epico epicos equip equips erial eriales
erice erices erios eros erra erras erro escanada escanadas escanado escanados escando escane escaneando escaneara escanearas escaneis escanemos escano
escanos escobes escoged escogeis escogi escotes escritor escroto escrotos escruto escuelan eses esos espaciosa espacioso esparcio esquejas esquema
estad estais estana estaneis estano estantes estay estebes esteis estense ester esters estese estio estios estoy estrellais estrellan estrellando
estrellar estrellaros estrellase estrenes estres estro estros eter eteres ether ethos etiquetad etiquetais etiquetan etiquetar etiquetase etnia etnias
evada evadas evado ever excepta excepted exceptues exceptuo excerpt fabril fabriles faced facer facet facets facies facturad facturais facturan
facturar facturase fade fades faeces falla falleis fallo falo falso falsos familial fanos farce farces farther fasces fase fases fathered fatter fauces
favored faxes faze fazes fiare fiares fices fiches fiel fielded fielders fiele fieles fieltra fieltras fiends fiera fieras fies fife fifes filamentosa
filamentoso filamentous filed filio filtrad filtrais filtran filtrar filtrase finad finders fine fined fines fins finto fired firework firm firmad
firmais firman firmar firmase firme firmes firms firs fished fishers fishy fito fitos fixes fizz fizzes flake flakes flashed flashers flashest flashy
flavor flax flaying flight fling floe floes flood floor flora florea floreas floree florees floreis floreos flotes floto flowed flowered flowery
fluente fluentes fluor fofo fofos foil fold folded fond fondeo fondon font foot footballers foots fore foresta forested foresteis foresters foresto
forges forjes fork forma formas formed formeis formo formularos fornes foro foros forum fotografa fotografas fotografiad fotografiais fotografian
fotografiar fotografiase fotografica fotograficas foton frack fractura fracturas frene frenes frete fretes frie fried frien friended friendo fries
frios frita fritas frites frock froga frogo frogues fronted frotes froto frui fruir fruited fruity frutad frutais frutal frutan frutar frutase frutes
fruya fruyas fuer fuerais fueran fuerza fuerzas fugo fulera fuleras funas fund fundes fundo fundos fura furas gafa gafad gafais gafase gafo gafos gaga
gago gagos gaje gajes galera galeras galerita galeritas galgo galgos gallea galleas gallega gallegas gallera galleras gamed gamer gamest gamey gamin
gamines gane ganes gantes garcia garcias gardened gardeners garfas garita garitas garito garitos garren gasses gasta gastas gasto gastos gastronomia
gastronomias gastronomy gatea gateas gateo gavota gavotas gaya gayas gayer gayo gene genero generos genes genre genres gent gentle gentles gents gesta
gestan gestas geste gesten gestes gesto gestos giles girdles gires giro gises glads glas glase glasees glases glassed glassy glazes glob globosa
globoso globs goda godas goddess godo gofra gofras golas gold goldenest goleen goodies goody goof gooses gorda gordas gorrea gorreas gorrino gorriona
gorron gorrones grade graden grades grads grafia grafias grafico grain grais grame grames grana granas grand grandee grandees grander grandest
grandfathered grandparent grands grane granee granees granes grasa grasas grasos grasps grassy grata gratas grato gratos greened greenest greyed
greyest grid grids grins grips grisea griseas grisee grisees griseos grist grisu grisues grits groad groom gropes gros grouped groupers groupies gruis
grupa grupas guaitar guara guaras guard guardais guardan guardaos guardara guardaras guardareis guardarla guardarlas guardarles guardarse guardase
guarden guardia guardias guards guarida guaridas guarra guarrada guarradas guarras guas guata guatas guiar guiares guita guitad guitara guitaras
guitareis guitarse gurda gurdas gust gustad gustais gustar gustara gustarais gustaras gustariais gustarian gustase gusts haba habas habiais habian
habida habidas habita habitas habiz habria habrias haca hacas hace haced hacerles hacerse haces haciais hacian hacina hacinas hacker haga hagas hair
halla hallas halve halves halving hamburgues hammed hammered hank hapless hardens hardest hardy hare hared hares hastia hastias haven havens hayais
hayal hayan hays hazes heard heating heave heaves heaving hechor helad helador helando helaros heleado heleados helgado helgados helicoptered hello
hellos hermanad hermanais hermanan hermanar hermanase hermanda hermandas hermando hermanea hermaneas hermaneo hide hides hiera hieras hierban hierva
hiervas hies hina hinas hino hisses hite hites hive hives hoard hoarse hoce hoces hojea hojeas holgar holgares holidayed hombrea hombreas hombree
hombrees hombreo homed homer homers homey homeys homie homies hone hones hooter hora horas horde hordes horsed horsey hoto hotos housed hows hozo huire
hunas hundo hunos identify ideo idos ierra ierras iguale igualeis ileon ileones ilion iliones imaged imano impresiona impresioneis impresiono
impression incide incides indo inferior inferiores infierno infiernos info informativo informativos ingles inset insider insiders insidie insidies
inspect insto insude insudes inter interes intro intros inverno invoiced iones irles iros isas islam islanders islandesa ivierno iviernos jala jalas
jaquel jaqueles jauto jautos jello jellos joust juanes jubo jubos jugado jugados jugosa jugoso jugs juguete juguetea jugueteas juguetee juguetees
jugueteos juiced juicer juicers julo julos jume jumes juna junce junces juncio junen junese juni junido junidos junimos junior juniors junis juntad
juntais juntan juntar juntase junte juntes justa justeis justest justo juta jutas juts juzgando juzgo keel keepers ketch ketches keyboarded keyboarders
kneed knight labeled labelo laca lacas lacea laceas laces lacha lachas lack lacta lactas lacte lactes ladeo ladeos ladro lads lags laguna lagunas laido
laidos lama lamas lambel lambeles lame lames lanchar landscaped landscaper landscapers lane lanes lano lardo lardos lares larger largess largest largo
largos largue largues lases laso lasos lass lasses lasta lasted lasteis lasto lastres lates lato latos lats laudo laudos launa launas launched
launchers lavador lave laves lavo laxo laxos laya layas layer layo leaches leases leashed least lefter lego legos legra legras lela lelas lelo lelos
lemon lenes leno leona leonesa lera leras leste lestes letea leteas leton letones lettered leva levar levares levas liado liados libare libares libe
liber libere liberes libero liberta libertas libes libo libraos librar librares libree librees libreis libren librera libreras librese lides liebre
liebres liego liegos ligar ligares lighted lightening lightens lighters lightest lighting lightninged ligo limon limones lina linas lines lino lionesa
lioness lipes lips lire liron lirones lisa lisas list listad listais listan listar listase lists lita litas littoral llago llamadla llamadlas llamadlo
llamadlos llamadnos llamador llamais llaman llamando llamara llamaras llamareis llamarles llamaros llamarse llamase llameada llameadas llameado
llameados llamear llameares llamee llamees llameis llamen llameo llamese llamo llana llanada llanadas llanas lleca llecas llega llegar llegares llegas
llevad llevadla llevadlas llevais llevan llevaos llevara llevareis llevarla llevarlas llevarles llevarse llevase lloro lloros lloviendose llueva
lluevas loado loados loam loas loaves lobo lobos localizad localizais localizan localizar localizase lock locomotor locro locros lodo lodos loen logis
logon logons logs loin longo longos looked loom loon loor loquees lores lose loses loud loving lower lowers luce luches lucres ludes luengo luengos
lugres luja lujas luma lumas lunar lunch lunches lushes lustracion lustraciones luvia luvias luxes lying macada macadas macado macados macar macares
macas macases maches made madores madrea madreas madree madrees madreo madure madures maesa maesas magma magmas magno magnos mago magos magosto maja
majas majo majos mala malas males mall malles mallo mallos mamad mamais maman mamar mamase mamma mammas mamo mana manado manados manana mananas manas
manco mancos mandaos maneo manes mango mangos mangy mani manido manidos manio manis manly manor manors manosa manoso mans manso mansos mantes manto
mantos manzanar mapea mapeas maps maqui maquis maraca maracas marcador marcais marcan marcando marcara marcaras marcareis marcarles marcaros marcarse
marcase marcea marceada marceadas marceado marceados marcear marceares marceas marcees marces marchada marchadas marchado marchados marchar marchares
marchas marched marcheis marchers marchese marcho marcia marcias mare mares marica maricas mariposea mariposeas marizo mark maro maron marones maroon
maros marre marres marrillo marro marshes marso marsos martilleo martilleos mascot mascots match matches matees matematica mato matron matt mattes
matzo matzos mayeo mayes mazana mazanas mazno mazo mazos mealy meando meant mear meares mearles meas measles meato meaty mecio meda medal medas medi
medico medicos medido medidos medimos mediros medis medito medo medos meet meets meje mejes mejo mejoria mejorias mela mella mellas mello melsa melsas
memez memo memora memorais memoras memores memorial memorials memoriza memorizas memos menaje menajes mene meneo menes menor mensa mente mentes mento
menues meon mere meres merme mermes mero meros mesad mesais mesan mesar mesase mesias mesma mesmas mess mesto mestos meta metal metales meted metedla
metedlas metedlo metedlos meteis meten meteor metera metered metereis meterla meterlas meterles meterlo meterlos meteros meterse metier metieres meto
mewl meza mezas miando miano miar miara miaras mias michas micho michos micra micras microwaved mida midas miera mieras miga migas migo migra migras
milk minera mineras mino mirad mirada miradas mirado mirados mirais miran miraos mirar mirase mirla mirlas mirra mirras mirza mirzas misio missiles
mita mitas mito mitos mitra mitras mocean mocil mociles mode modela modeled modeleis moer moeres mofada mofadas mofado mofados mofe mofes mofo moho
mohos moises mojo mojon mojones mojos molas molon molones momo momos mondo mondos monees moneo money mongo mongos monitora monitoras monitored monk
monkeyed monks montaba montabas montan montanea montaneas montees montes mooned moons moot moots mora morador morando morara moraras moras morcada
morcadas morcado morcados moro moron moros morrada morradas mostear mosteares mosto mostos mostrad mostrara mostrareis mostrarles mostrarse moteo moth
mothered motones motor motorbiked motorcycled motors motto mottos moused mouser mousers mousey mousse mousses moved moveis moveos movera movereis
moverse movibles movieres moviese movio moyo moyos mtro mucas muchachea muchacheas muchacheo muck muco muer mueres mueso muesos muestran mueva mueven
muevo muira muiras muisca muiscas mulch mulches munas munch munches mundo mundos muneres mura muras musca muscas mushes mushroomed musi musia musias
musicad musicais musical musicals musican musicar musicase musico musid musida musidas muso musses nadad nadado nadados nadais nadan nadandose nadar
nadase nagua naguas naire naires naked name names nantes naos naranjal nares nasa nasas naves neared nearest nebulae nebular needed needles needy
negada negadas negado negados negar negara negaras negares negaros nego negral negrea negreas negreo negror nerd nested nestles nets nevando nevar
nevara nevaras nevares neve never nevo newt nias niche niches nidio nidios niece nieces niela nielas nieva nievas nieven nievo nigh nighties nighty
ninea nineas nineo ninfa ninfas ninfo ninfos ninja ninjas nite nites nito nitos nocturnal nodo nodos noes nombra nombreis nombro nona nonas nono nonos
noose nooses norte nose noses noshes notad notais notan notar notase notches notching noted noteis noten notese noting notro notros nova novais novas
novo nublad nublando nublaros nuble nubles nubs nuder nudo nudos nueve nueves nuncio nuncios oats object objeto obre obres obscura obscuras obscuro
obscuros ocas ocena ocenas odes odor oeste officer officers oficia ofician oficias ogro ogros ojos olden older oleas olias olio olios ollar ollares
ollas omanes oncean onde opero oponer oponga opongas oprima oprimas oprimo opuesta opuestas orad orante orantes oras orca orcas orce orces orden
ordenad ordenado ordenadora ordenais ordenan ordenara ordenareis ordenarlas ordenarse ordenase organice organices organized organizer organizers orlas
orto ortos osada osadas osado osados oses ostra ostras otar otea oteas oteo otero oteros otona otrosi otter outdoor outer outsider outsiders oven over
oves ovino ovinos oxean paca pacas pace packaged pacto pactos padecida padecidas padrea padreas padree padrees padreo paged pagel pager pagers paginad
paginais paginan paginar paginase pago pagos pags pague pagues paico paicos paining paira pairas paire paires pajarea pajareas pajareo paje pajeara
pajearas pajee pajees pala palaces palas paleas paler palier palieres palla pallas palma palmas palomar palomea palomeas palpa palpas pampa pampas
pamper pampers pane panes panetes pano panoramic pansa pansas pant panting pants papad papais papal papan papar papase papaw papaws papea papear
papeares papeas papee papelea papeleas papelee papelees papelero papeleros papeo papera paperas papered papero paperos papery papes paps paquee paquees
parad parado parados parais paran paraos parar parase parca parcas parce parcela parcelas parceled parceleis parcelo parces parch parda pardas pardilla
pardillas pardo pardos pare parece parecen pareces parecia parecias pareles parella parellas parent parezca parezcan parezcas pari paria parias parida
paridas pariente parimos parity parkas parked parla parlas parles paros parquet parquets parra parras parre parries parro parroted parry pars partala
partalas partea parteas parted partee partees parti partia partias partid partidla partidlas partied partiese partiles partira partiras partis partly
partos parva parvas pasadnos pasador pasais pasaje pasan pasaporteis pasaporten pasara pasaras pasareis pasarla pasarlas pasarles pasarlo pasarlos
pasaros pasarse pasase pasea paseada paseadas paseandoos paseandose pasear paseares paseas paseles pases pasha pashas pasma pasmada pasmadas pasmado
pasmados pasmar pasmares pasmas pasmes pass pastad pastada pastadas pastado pastados pastais pastan pastares pastase pastea pasteando pasted pastee
pastees pasteis pastelea pasteleas pastelee pastelees pasteo pasties pastos pasty pata patas patch patches pate patees patella patellas patents pateo
pathos patina patinas patio patios patois patosa patoso pats patties patty pauper paupers pausa pausada pausadas pausado pausados pausar pausares
pausas pave paves paya payas payer payes payo payos peaces peas pecado pecados peches pecs pectes pedo pedos pedro pedros peera peeras pees peimos
pelas peleas pelicular pello pellos pelotea peloteas pelta peltas penero peopled peor pequeis pequemos pera peras perche perches perdon perdona
perdonas perdones peri periodic peris perito peritos perk perks perlo perno pernos perol perones perora peroras peroro personad personae personais
personal personals personan personar personase personeis persono perta pertas pesado pesados pescad pescador pescando pescaros peses pesque pesques
peste pestes peto petos phage phages phoned phoney phoneys phonies photographed photographers photography photon photons piara piaras piazza piazzas
picaos piceo piceos picked pickers pickets pickles picky picon picor picosa picoso pictured pido pieces pied pier pierda pierdas pillo pillos pina
pinas pinata pinatas pinch pines pingan pinked pinkest pinkies pinky pino pintad pintais pintaos pintar pintase pintea pintean pinteas pintes pinto
pintos pints pioles pios piques pirado pirados pisa pisada pisadas pisado pisados pisara pisaras pisas pisco piscos pita pitan pitas pizarral pizazz
pizco pizzazz placad placais placan placar placase placea placed placee placees placeis placers placi placia placias placo plaga plagas plago plaint
plaints plana planas plancha planchas planco plancos planed planee planees planen planera planeras planeres planese planets planga plangas plani planis
plank planks plantad plantais plantan plantar plantase plante plantea planteas planted plantee planteis planters plantia plantias plasta plastas plata
platas plateo plates play playo playos plays plazca plazcas plea plead pleads please pleats plecas plenas pleon pleones plepas ples pliant plied plight
ploma plomas plum plumea plumeas plums plunges poblo pock poco pocos podada podadas podado podados podaria podarias podia podias podra podras podriais
podrian podrida podridas polaca polacas poleas poles poll polleo polls pololo pololos polos ponder ponderes pondria pondrias poned ponerles ponerse
pongais pongan pongase poodles pooled poop porfia porfias porga porgas porra porras port porta portas portes ports posando posara posaras posaros poser
posted posteriori posters postes postores postreis postren posture postures poto potra potras potro potros powder powered poyo poyos prates preces
precious preference preferences preferencia preferencias prena prenas prenda prendas prender prensad prensais prensan prensar prensase presa presas
previos priado price prices prick primad primais primal priman primar primase primaveral prime primea primear primeares primeas primed primee primees
primeo primera primero primmer primor primp primps prisma prismas procesado profa profas professor program programad programais programan programar
programase programs promo promos pros prosa prosas prose psst puara puaras puck pude pueda puedo puentea puenteas puentee puentees puenteo puerro
puerros pues puked pulieres pulpy puma pumas punas punete punetes punk punos punta puntan puntas puntura punturas purpler purplest quanta quart quarto
quartos quarts quedar quedares queramos queria querias querra querras querriais querrian ques queseo quia quias quiebro quiebros quier quieta quietar
quietares quietas quieto quietos quijero quijeros quine quines quinta quintar quintares quintas quisierais quisieran quista quistar quistares quistas
quit quitad quitais quitan quitaos quitara quitareis quitarla quitarlas quitarles quitarse quitase quits quota quotas raba rabas rabbi rabbited races
racked rackets radico radii radiosa radioso rafter ragua raguas raian raices raido raidos rained rainy raja rajas rakes rallo rallos rama ramas randa
randas range ranges ranos rapines raquees raques raquis rash rashes ratines ration rato ratona ratoneis ratono ratos ravel raves ravines rayeres rayon
rayones rayosa rayoso rays read ream reames rear reares reas reate reates receipted receptes recibi recibio recibis recino recio recios recorre
recorres recorteis recorten redito reditos referenced referenciad referenciais referencial referencian referenciar referenciase referencie referencies
regletea regleteas reios relative relejo remo remoces removed removeis removers removi rencontrar rencontrares rencuentra rencuentras rende rendered
renes rente rentera renteras rentero renteros rentes reoca reocas reojo reojos repetia repetias repetid repetira repetiras rescrito rescritos resquemas
resta restan restanes restas restauran reste resten restes resto restos retracto reunio reverence reverences reverencia reverencias revery reyes rian
rica ricas riced riceis ricen riches rick rickets ricos ride rides ridge ridges rieres ries rife rifer rifes right rija rijas rijo rill rima rimas rimo
rines rink rinks rioja riojas riostro riots rips risa risas rise riso risos ritos rivera rivet rizos roana roanas roar roas robad roce rocha rochas
roche roches rocia rocias rocies rocked rocker rockers rocketed rocky roda rodad rodal rodales rode rodena rodenas roes rogad roia roias rojal rojea
rojeas rojeo rola rolad rolas roma romas romo romos rompa rompas rona ronad ronas ronca roncas rone rones rono rook roomed roomers roomy roques
roquetes rorad rosais rosan rosar rosase rosee rosees roseis rosen roseo roseos rosjo rosjos rosta rostas roste rostes rosto rotad rouse rouses route
routed rover roza rozad rozas ruana ruanas runas runos ruta rutas sable sables sacadme sacais sacaos sacara sacaras sacareis sacarla sacarlas sacarles
sacarme sacarse sacase saces sacha sachada sachadas sachar sachares sachas sacia saciada saciadas saciar saciares sacias sacra sacras sacres sacs sades
saeta saetas saga sagas sage sages sago said salaces salada salado salais salando salar salares salase salases salaz salce salces salda saldad saldas
salde salden salead salean salee saleen salees salega salegan salegas salego saleis saleo salep saleps salesa salgais salgando salganse salgar salgase
saliais saliamos salian salica salicas salid salida salidas salieres salina salinas salines salinos salios salirse salis salitres saliva salivas salivo
salla sallad sallas salle sallen salles salma salmad salmas salme salmen salmes salmon salmones salmos salomes saloon salpa salpas salsa salsas salso
salsos salta saltad saltado saltados saltan saltandoos saltandose saltas salte salteando salten saltes salto saltos salva salvad salvan salvaos salvas
salve salven salves salvia salvias salvoes samarilla samarillas sanad sanded sanders sandez sandwiched sandy sane sanees sanos sans santigua santiguas
santiguo sapa sapas saquea saqueas saquee saquees saqueis saqueles saquen saqueo saqueos saquese saves sawn scab scale scales scam scanner scant scar
scares scars scats scenario scenarios schooled scream screened seam seances searched searchers seas seat seating seats secta sectas secuela secuelas
sedan sedanes sedero sederos seep seeping seethes sega segas seleccion seleccionadla seleccionadlas seleccionadlo seleccionadlos seleccionador
seleccionais seleccionan seleccionando seleccionar seleccionara seleccionaras seleccionase selecta selecto self selfish sella sellas sello sellos
semanal sena senada senadas senado senados senas sender sendereo senders senes senior seniores senna seno senorea senoree senorees senoria senorias
sensible sensor sensores sentadla sentadlas sentadlo sentadlos sentando sentaos sentara sentaras sentaros seor seoras seores sepan separad
separais separan separaos separar separase septets sera seran seras serer serve served serves servido servidora sesee sesees setenes seto setos sets
settees sever severs sewn sexan sexta sextas shake shakes shale shard shave shaves shaving sheer shes shies shitting shlepping shoe shoed shoeing shop
shores short shoves showed showers shown showy shuttled sicken side sierran sifting sill sillar sillin sillines sills silo silos simmer simular
simulares sintio sirio sirios sirtes sitar sitars siting sito sitos situo sketched sketchy slake slakes slept slice slices slid slider sliders slight
slitting slummer smallest smother snaked snip snipes snores snort snowed snowing soap soaps sobar sobare sobares sobe sober sobers sobes sobra sobreis
sobren sobrero sobreros sobro soca socas soda sodas soez soft soga sogas sola solas soldo soleo solfa solfas soli solide solides solio solios solla
sollas sols solto sombre sombreo sombres sone sones sonria sonrias sonriendoos sonriendose sonrosa sonrosas sopad sopais sopan sopar sopase sopea
sopeas sopes sopla soplas soplo soplos sopo soportes sops sora soras sorbe sorbes sore sorta sortea sorteas sorted sortee sortees sorteos sorters
sorties sota sotar sotas soul souped soupy sowing sows spaced spacey spade spades sparing spark spas spitting spool spores sporing sported sporty spot
spots sprig springy sprint sprinted sprinter sprinting sprung squirreled srta stable stables stag staged stags stair stairs stale stales stand stared
stark start starts starves stat state stats stave staves stoned stoner stoners stoney stool stools stores stork stormed stormy strain strains struck
subset summed summered summery sumo sumos sunder suportes swab swain swam swank swatch swatches sweet swept swine swines tabes tablea tableas tabled
tablee tablees tableis tablen tableo tableta tabletea tableteas tabletee tabletees tabule tabules tajen take talado talador talados tale talen tales
tank tanques tara taras tardecer taren tarjetea tarjeteas tarry tars tart tartan tartans tartar tartars tarts tasa tasas tata tatas taxies tazad tazais
tazan tazar tazase team teams teas tecle tecleado tecleados tecles tecnologica tecnologicas teem teen teja tejas tejemos tejia tejias telef telefoneo
telegrama telescoped telescopico telescopicos televiso telex tell temais teman tememos temes temia temias tendemos tendia tendias teneos teneros
tengais tenganse tengase teni teniais tenian tenida tenidas tenira teniras tenis tensemos tentemos tento tepe tepes termas tern ternes terree terrees
testa testan testas teste testen testes testo than thanked thees their these thicket thickets this those thous thrash thrashes threw tiara tiaras tias
ticker tickers ticketed tienden tiendes tienten tientes tier tifa tifas tigers tigresa tigress tike tikes tilo tilos timada timadas time timen times
tine tines tinto tintos tios tipi tipis tips tirad tirais tiran tiraos tirar tirase tire tiria tirias tita titas titen titeres toad toado toados toads
toady toas toca tocas toco toen toes tofo tofos togoles togs toil toils toke tokes tolda toldas toldo toldos toll tolls tomad tomadla tomadlas tomara
tomaras tomeis tomen tomese toms tonada tonadas tonal tonales tondo tondos tone tones tono tonos took tooled topica topico topo topos toque toques
toral torales torda tordas tordo tordos tore toree torees torment tormentar torments toro toros torrea torreas torree torrees torreis torren torreo
torte tortes tosa tosas toser toso toss totaled tots towed towered trabajosa trabajoso trabamos traces track traeles traen traes traian traina trainas
trained trainee trainees trainers trajin trajines trans transbordado transbordadora trashed trashy trata tratas traveled travelers traza trazas treas
trece treces treed treks trema tremas treme tremes trena trences trend trends treno trentes treos trepe trepes tress tria trian trias trice trices
trick tries trines trios tripos trique triques troja trojas tropa tropas tropic trosas troys truces trucked truckers truckles truco truenes trues
truques tsar tsars tuck tulio tunas tundo tupo tura turas twine twines ucase ucases ulna ulnas ultimad ultimais ultiman ultimar ultimase umping unais
unase undoes undosa undoso uneres unes unias unio unis unjas unset unta unto unzas upara uparas urban urnas uros usala usalas usale usales vacad vacais
vacan vacar vacase vacia vacias vacua vacuas vado vados vale vales valgo valleis vallen valon valones vanes vano vaquees vaques varees vares vasca
vascas vasco vascos vase vases vasto vastos veanles veanos veanse vedan vede vedes vedla vedlas veer vega vegan vegas vegetable vegetales veian vejan
vejo vela velan velas vello vellos vena venas venero vengad vengais vengan vengar vengase venta ventaba ventabas ventaja ventajas ventanal ventanea
ventaneas ventas ventera venteras ventero venteros ventilado vera veraneo veraneos veranes veras verdea verdeas verdee verdees verdeo verdeos vere
vernos verse verses very veste vestes vetan vezan viajeis viajen vides vienes vies vieses viewed viewers villager villagers villaje villajes vimos
vinco vincos vinosa vinoso violando violenta violentas violet violets viraje virajes vireo vireos visa visaje visas viseo visita visitas vistais vistan
vistase vita vitas vocean vocees voces volado volados volandose volcamos volcarnos voleando voraz vosees wafer wage wager wages waiter waive waives
waking waling walling wallpapered wanted waster watched watchers watered watery watt waved waver wavers weave weaves weeding weer wench wenches were
wheat whereas whet whine whines whiten whitens whiter whitest whits whizzes wick wide widow widows width wife wince winces wind windowed winds wined
winger wins wintered wintery wired wireds wishes witch witches withers wizzes wore wrack wrenched wring writhes yagua yaguas yearn yearns yeas yeguar
yellowed yellowest yesar yesares yodures yogur yogures yolas zahora zahoras zalee zaleen zalees zapateos zapatilla zapato zaque zaquee zaquees zaques
zeta zetas zopa zopas zulla zullas zullo zumbo zumosa zumoso zums zunas zuno
""".split())
