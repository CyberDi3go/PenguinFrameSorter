# Estado de Penguin Frame Sorter 1.0-dev

[English](STATUS.md) · [Pruebas](RESULTADOS.md) · [Formatos](FORMATOS.md) · [Seguridad](SEGURIDAD.md) · [Avisos](AVISOS.md)

**Decisión de uso · Pendiente de validación. Solo material desechable.** No se ha explorado el equipo del destinatario. No hay aprobación de Arch Linux, reputación previa del ejecutable ni auditoría de seguridad independiente. Si tu condición es ejecutar exclusivamente aplicaciones con ese respaldo, no inicies PenguinFrameSorter. La entrega de revisión se puede leer como texto.

| Estado | Significado |
|---|---|
| Implementado y probado | Hay código y al menos una comprobación favorable dentro del alcance indicado |
| Implementado sin probar | Hay código para esa vía o condición, pero falta una prueba específica |
| Pendiente | Falta una parte de la función o de su validación |
| Bloqueado | La comprobación necesita recursos que no están disponibles o una acreditación que el proyecto no puede otorgarse |

Consulta los criterios, observaciones y resultados negativos en `RESULTADOS.md`. `AVISOS.md` contiene la revisión de avisos de los paquetes fuente. El repositorio público contiene código en desarrollo. Siguen pendientes la revisión del nombre y la distribución de binarios al público. `FORMATOS.md` separa detección, análisis, campos interpretables y copia. `SEGURIDAD.md` describe los procesos y límites de confianza.

## 01 · Originales y metadatos

| Requisito | Estado | Alcance y límites |
|---|---|---|
| Vista de lectura desde Linux y bloqueo de escrituras | Implementado y probado | Montaje privado de solo lectura y filtros acumulativos. Se admite un origen ya montado en solo lectura. Lector por descriptores. A, B y C |
| Preservación de nombres, contenido, fechas y atributos en origen | Implementado y probado | Cotejos independientes de árboles desechables, uso de `O_NOATIME`, protección de lectura al cancelar o cerrar por la fuerza. Sin funciones de borrado, conversión, reparación o edición de los originales |
| Separación de ubicaciones y exclusión de alias | Implementado y probado | Comprobación por componentes, identidad de montaje, dispositivo, inodo y ascendencia. Sin enlaces simbólicos, montajes internos ni directorios compartidos entre origen, catálogo y destino. Se reservan el código, los modelos, la autoridad de pantalla y el menú |
| Preservación de metadatos internos | Implementado y probado | Copia por bloques sin recodificación. Dos comparaciones íntegras con SHA-256 y bytes para una salida nueva, antes y después de publicar. Contraste de campos legibles, aviso si faltan lectores. E e I |
| Auxiliares y relaciones | Implementado y probado | XMP, AAE, JSON de nombre completo, DNG y JPEG, Live Photos y componente incrustado de movimiento en los casos sintéticos. Se mantienen los nombres y los bytes. Las asociaciones dudosas requieren revisión |
| Modificación, acceso, nacimiento, cambio de estado, permisos y atributos en destino | Implementado y probado | Se cotejan individualmente. Se restringen permisos y atributos peligrosos. Las fechas de nacimiento y de cambio de estado de la copia pueden diferir. El informe conserva las diferencias. I y F |
| Copias entre volúmenes del laboratorio | Implementado y probado | En un núcleo virtual de Arch se verificaron y revalidaron 12/12 rutas entre Btrfs, XFS, exFAT y ext4. exFAT solo como origen. Se rechazó un alias de subvolumen y se respetaron las exclusiones. I |
| Todas las variantes de archivos y sistemas de archivos del usuario | Bloqueado | Sin autorización para acceder a ellos. En un volumen de capacidad o precisión inferior pueden quedar incidencias o diferencias. Se comprobó la pérdida de precisión en ext4 sobre un disco virtual con inodos de 128 bytes y se hizo además una simulación |

## 02 · Selección y trabajo

| Requisito | Estado | Alcance y límites |
|---|---|---|
| Inicio y selector gráfico local | Implementado y probado | Estado de motores y de aislamiento, selector propio sin historial ni vistas previas. Ninguna búsqueda de bibliotecas personales al abrir |
| Español, inglés y temas de sesión | Implementado y probado | Español y tema oscuro iniciales. Cambio a inglés antes de abrir un catálogo. Tema claro opcional, sin preferencias persistentes. Se comprobaron los dos recorridos gráficos y sus resultados. Se validó que la ayuda de evaluación y las categorías fueran legibles en ventanas de 740 y 1.060 píxeles en ambos idiomas |
| Prueba opcional sin guardar | Implementado y probado | SQLite solo en memoria, sin carpeta de trabajo, menú ni copias durante la prueba. Se descartan el perfil y las decisiones al salir. Tope de 5.000 entradas y 128 MiB del catálogo. Se verificaron la protección de escritura, el cierre forzado y el rechazo con intercambio persistente de memoria |
| Árbol, casillas, selección múltiple, filtro y lista de raíces | Implementado y probado | Casillas, Ctrl y Mayús, filtro de nombres visibles y rutas por lotes. En los dos idiomas se verificaron 2.013 carpetas en tres páginas solicitadas por separado. Se cuenta la raíz marcada y se evita recorrer su interior. C |
| Perfil, reanudación, cambio de representante y revisión ante cambio de identidad | Implementado y probado | Perfil por catálogo y origen. Se conserva el progreso necesario para reanudar. Si una raíz excluida se ha sustituido o ha desaparecido, se bloquean el análisis y el paso al buscador hasta revisar expresamente las exclusiones señaladas. Al cambiar de perfil se descartan el filtro de búsqueda, las miniaturas y los datos de las vistas anteriores. Las salidas físicas anteriores se mantienen. A y C |
| Muestra diversa y análisis completo | Implementado y probado | Hasta 96 contenidos distintos. Entre hasta 192 candidatos de varias carpetas, formatos y épocas, se da prioridad a combinaciones de cámara, fecha y aspecto visual poco frecuentes. Elegir toda la selección o reanudar permite continuar sin confirmar una imagen cada vez |
| Cobertura de la muestra | Implementado y probado | Sobre 105 imágenes sintéticas se conservaron dos dispositivos, dos épocas y once combinaciones visuales. Una muestra acotada puede omitir escenas o dispositivos. La fecha de archivo usada para seleccionar no se atribuye a la captura |
| Progreso, pausa, cancelación, avance parcial y recursos | Implementado y probado | Fases, contadores, bytes, ritmo, estimación cuando hay suficientes observaciones, memoria y espacio. Se verificó la cancelación con dos decodificadores activos y la reanudación tras excluir la rama. Las entradas parciales permanecen ocultas hasta resolver la privacidad |

## 03 · Seguridad y privacidad

| Requisito | Estado | Alcance y límites |
|---|---|---|
| Red entrante y saliente | Implementado y probado | Filtro desde el lanzador, espacios privados y cierre de sockets con nombre después de iniciar Qt. Sondas activas y observación separada en una red virtual cerrada. D y J |
| Canales e aislamiento de trabajadores | Implementado y probado | IPC por pares UNIX anónimos, lectura por descriptor, procesamiento efímero, raíces separadas para catálogo y exportación. La única conexión gráfica ordinaria es el servidor X11 local. Se verificó que el campo de origen no tomó el control del portapapeles ni de la selección primaria de X11 en las dos pantallas sintéticas |
| Restricciones para rutas remotas, especiales, enlaces y automontajes | Implementado y probado | Tablas de prueba y alias reales de laboratorio. No se montaron recursos remotos. Solo deben usarse discos locales conocidos y ajenos a sincronización |
| Datos no fiables y límites | Implementado y probado | Mensajes acotados, texto plano, rutas por componente, bloqueos de ejecución externa, límites de memoria, dimensiones y tiempo, códecs aislados, sin apertura de referencias de red. El cálculo nativo comprueba formas, tamaños en bytes, alineación y solapamientos. E |
| Protección ausente | Implementado y probado | Rechazo antes de acceder al contenido, sin alternativa insegura. Una avería nativa muy temprana puede impedir incluso el aviso gráfico. Códigos de salida en `SEGURIDAD.md` |
| OCR, códigos y registros | Implementado y probado | Tesseract y ZBar en memoria. Pruebas de errores, marcador privado y diarios aislados sin coincidencias persistentes. Se controla el intercambio y se desactiva el OCR si no es seguro. K |
| Cifrado del catálogo | Implementado y probado | Argon2id y SecretBox por campos, permisos privados y rechazo de clave incorrecta. Quedan campos estructurales visibles. No cifra las copias ni el origen |
| Apertura defensiva del catálogo | Implementado y probado | Comprobación de estructura, permisos y encabezado. Catorce rechazos de laboratorio sin sobrescrituras y reapertura normal cifrada. Una base con la estructura esperada aún puede contener datos no fiables |
| Modelos, carga desde disco y comprobación de sumas | Implementado y probado | Incluidos y cotejados con el inventario. La importación de reemplazo exige el conjunto completo de la misma versión. Tras importación se emplea CPU. La carga no usa deserialización de objetos de pesos |
| Confianza en el equipo, entorno gráfico, hibernación, hardware y servicios externos | Bloqueado | El programa no administra esos componentes. Ninguna promesa de invulnerabilidad, neutralización de malware preexistente o ausencia de rastros creados por terceros |

## 04 y 05 · Formatos, conjuntos y repetidas

| Requisito | Estado | Alcance y límites |
|---|---|---|
| Firmas y recuento de entradas | Implementado y probado | Nombres aleatorios, mayúsculas, Unicode, extensiones falsas o ausentes, vacíos, permisos y omisiones justificadas. Una imagen llamada como un documento que se omite deliberadamente puede quedar fuera |
| Imágenes, GIF y otras animaciones, DNG, vídeo y HDR | Implementado y probado | Casos concretos de la matriz. Análisis por instantes y refinamiento. Vista SDR de HDR aproximada. No se garantizan perfiles de color profesionales ni la observación de todo el vídeo |
| Conservación de muestras de metadatos RAW | Implementado y probado | Se conservaron las diez rutas. LibRaw proporcionó vistas de dos DNG, una NEF y una RW2. Quedaron en fallo de análisis seis rutas de CR2, CR3, RAF, MRW y RAW genérico. E e I |
| Un RAW completo y tres AVI | Implementado y probado | LibRaw reveló un CR2 de 3596 × 2360. Se obtuvieron siete muestras por vídeo en Cinepak, FFV1 y MSMPEG4v3. Se comprobaron seis copias con dos repeticiones y se respetó una exclusión. E e I |
| Otros RAW completos y variaciones de cámara | Implementado sin probar | Se intenta la vía de LibRaw y la vista integrada cuando se puede. Sigue pendiente verificar más cámaras y sus variantes con negativos completos de procedencia acreditada |
| Conjuntos y versiones | Implementado y probado | Identificadores y metadatos cuando se reconocen, nombres como indicio débil. Se separan las relaciones físicas de las lógicas y se mantienen las variantes. E e I |
| Enlaces físicos y repetidas | Implementado y probado | Cuenta rutas y bytes por inodo por separado. Igualdad por tamaño, suma completa y bytes. Una sola principal y N−1 adicionales. Selección automática estable y cambio manual. B y H |
| Parecidos, comparación y ampliación | Implementado y probado | Huella visual con índice aproximado y consulta acotada para imágenes públicas. Se incluyen posibles ráfagas con contexto de captura. Las variantes exactas por bytes y las parecidas se tratan por separado. La acción **Ver grupo** permite ver las demás variantes. Ningún descarte automático |
| Exhaustividad de ráfagas, recortes, vídeo recodificado y contenido privado | Pendiente | El índice puede omitir variantes. No se indexan visualmente los elementos protegidos. El vídeo muestreado se mantiene en revisión privada |

## 06 · Etiquetas, personas e incertidumbre

| Requisito | Estado | Alcance y límites |
|---|---|---|
| Reconocimiento local y once categorías | Implementado y probado | CLIP ViT-B/32 de OpenAI, OCR en español e inglés y señales de formato, dispositivo y metadatos. Etiquetas múltiples con motivos y puntuaciones internas. Clases generales de perro, loro y otras aves |
| Capturas y recortes | Implementado y probado | La evidencia visual se contrasta con controles alineados y señales de texto. Se mantienen los casos débiles en revisión. Las imágenes de una pantalla física pueden confundirse con capturas o contener texto privado demasiado pequeño para leer. Se midieron imágenes completas, recortes y monitores sintéticos en G |
| Categorías ampliables, umbrales, referencias y correcciones por lote | Implementado y probado | El catálogo admite nuevos nombres y ejemplos. Un cambio de nombre no reentrena el modelo. Las referencias públicas positivas y negativas se reutilizan localmente. Hasta 48 por categoría y signo. Las decisiones manuales prevalecen. Se verificaron los lotes de 26 contenidos, la cancelación, la exclusión de datos de aprendizaje y la acción de deshacer en español e inglés, con y sin catálogo en disco |
| Mascotas individuales | Implementado y probado | Se exige evidencia de categoría y al menos dos referencias públicas positivas para sugerir identidad. La identidad queda como candidata. G funcional |
| Personas y rostros | Implementado y probado | YuNet y SFace opcionales para elementos públicos aptos, agrupación aproximada, nombres, separación, unión, falsos positivos y deshacer. No se asigna parentesco automáticamente |
| Protección preventiva | Implementado y probado | Pantallas con marcadores, acceso explícito, revisión privada por página, propagación a copias y componentes, ausencia de miniaturas en disco, autorización independiente de destino. Se incluye el vídeo muestreado y se protege todo cuando el OCR está desactivado |
| Salto por tema en vídeos | Implementado y probado | Tras la autorización, el visor y la revisión por página usan la primera muestra coincidente del tema elegido. En dieciséis secuencias construidas con fotos, 16 vistas coincidieron con la consulta directa por tiempo y 16 solicitudes sin revelar fueron rechazadas. Las etiquetas manuales no inventan instantes |
| Exactitud y alcance real en documentación sensible | Pendiente | Las señales de texto, códigos, documentos, conversaciones y categorías visuales son heurísticas. Hay riesgo de falsos negativos y falsos positivos. En la prueba de doce imágenes externas, todas requirieron revisión privada. Esto puede limitar la agrupación de rostros incluso en fotografías corrientes. No se ha certificado la detección de cada subtipo de documento ni de todas las imágenes de una colección |
| Evaluación separada | Implementado y probado | Medición por categoría, reserva independiente, exclusión de grupos de ajuste y relacionados conocidos. Datos pequeños y sintéticos en G, además de doce ejemplos externos reservados para una prueba de seis categorías. La búsqueda encontró las dos imágenes con personas entre cinco candidatas sin aceptar automáticamente ninguna de las dos |
| Precisión en colecciones particulares | Bloqueado | Las pruebas públicas y sintéticas no permiten inferirla |

## 07 · Revisión y exportación

| Requisito | Estado | Alcance y límites |
|---|---|---|
| Búsqueda visual independiente y exclusiones | Implementado y probado | CLIP local con consulta en memoria y orden por muestra. Sin OCR, rostros ni catálogo en disco. El selector de búsqueda rechazó cinco rutas externas y tres cambios de acceso. Siete cambios de identidad ensayados. Se probaron sugerencias, cambio de frase, parada, nuevas exclusiones, caducidad de autorizaciones, versiones en ambos idiomas y dos simulaciones de 200.000 fichas con 200.000 y 320.000 descriptores. `BUSCAR.md`. G y H |
| Galería, filtros combinados y consultas en español e inglés | Implementado y probado | Interfaz Qt oscura en tamaños compacto, normal y panorámico, mosaico ajustable, contadores y filtros con listas de meses, carpetas y cámaras públicas. Las consultas combinan etiquetas, términos conocidos en español o inglés y nombres de grupos. Se compararon ocho pares de consultas. La comprensión de lenguaje libre es limitada. Sin historial ni transcripciones buscables |
| Revisión múltiple y rápida | Implementado y probado | Lotes por selección o filtro, visor, comparación, zoom, navegación con flechas, marcas reversibles, posición de página guardada y deshacer. Apartar no excluye de la copia |
| Vídeo y animación | Implementado y probado | Visor local por fotogramas, sin audio y con frecuencia de presentación limitada. Muestreo temporal y puntos de revisión. No sustituye a un reproductor de fidelidad audiovisual completa |
| Plan previo y confirmación | Implementado y probado | Simulación sin crear salidas en destino, árbol y páginas, conflictos, rutas pendientes, asignación por bloques, margen de al menos 16 MiB o un 5 % y confirmación específica de la rama privada |
| Organización física | Implementado y probado | Carpeta nueva, nombres conservados, grupos de repetidas, fecha opcional, principales por contenido y todos los auxiliares asignados. Las etiquetas secundarias están en el catálogo y el manifiesto por identificadores. Se usan nombres de categorías predefinidas o identificadores para las personalizadas. Los nombres de las nuevas carpetas pueden estar en inglés o español, independientemente de la interfaz |
| Copia, no sustitución, recuperación e informe | Implementado y probado | Provisional exclusivo, sincronización, `renameat2` sin reemplazo, verificación final, control de atributos y revalidación al continuar. La pantalla privada ofrece el mapa bajo demanda. Probado con rutas largas, caracteres de control y nombres con bytes ajenos a UTF-8. B, E, F e I |
| Interrupción del invitado durante una escritura | Implementado y probado | Se detuvo una máquina virtual tras escribir el primer bloque. En el siguiente arranque de Arch se revalidó la salida anterior y se copió la que faltaba. Se conserva el provisional sin atribuirle éxito. F |
| Desconexión eléctrica y error físico no recuperable | Implementado sin probar | Tratamiento de errores de E/S y pérdida de identidad ensayado mediante inyección y sustituciones. Falta experimentar con hardware físico desechable |

## 08 · Recursos y reanudación

| Requisito | Estado | Alcance y límites |
|---|---|---|
| CPU, RAM, espacio, coste de lectura, IA y vídeo | Implementado y probado | Detección local y estimaciones a partir del trabajo real. Se muestra el motor usado, RSS de componentes y espacio. El pico agregado del banco no equivale a la memoria actual de la interfaz |
| Ahorro, Equilibrado y Máxima precisión | Implementado y probado | Un proceso en Ahorro. Hasta 16 en los otros dos según los hilos y la RAM, probados con 1 a 4. Lados de 672, 1.024 y 1.536 píxeles y muestreo de 3, 5 y 9 instantes más refinamientos, sujetos a recursos y formato. La integridad de las copias es común a los tres |
| GPU AMD opcional | Implementado sin probar | Existe código para amdgpu, lectura de VRAM y validación de la inferencia Vulkan. Verificación en una GPU AMD física · **Bloqueado** por ausencia de dispositivo. Vía de cálculo por software, pérdida del trabajador y recuperación mediante CPU comprobadas |
| Lectura acotada, paginación, reutilización y transacciones | Implementado y probado | Procesamiento por bloques y colas limitadas, vistas bajo demanda, índices de parecido, SQLite y control de escritor. Se comprueba de nuevo el inventario antes de reusar los resultados compatibles. Ensayos separados de 100.000 archivos independientes con 1.000 contenidos, 200.000 archivos con 2.000 contenidos, 200.000 rutas de ocho imágenes y 200.000 registros simulados distintos. H |
| Tamaño y duración de vídeos | Implementado y probado | Dos ensayos independientes. Un MP4 sintético disperso de más de 4 GiB se copió y verificó íntegramente. En un segundo MP4 de tres horas de colores repetidos se comprobó el acceso a distintos instantes y se verificó la copia privada |
| Rendimiento en un disco mecánico, muchas horas de vídeo real y 200.000 contenidos únicos reales | Pendiente | No se ha medido el comportamiento del almacenamiento del usuario. La velocidad observada en tmpfs no se extrapola a su equipo |

## 09 y 10 · Verificación y distribución

| Requisito | Estado | Alcance y límites |
|---|---|---|
| Pruebas automáticas A a K y muestra guiada | Implementado y probado | Banco con comparación independiente de datos sintéticos, protocolos específicos, recorridos gráficos y documentación. Las subpruebas no ejecutadas se detallan en `RESULTADOS.md` |
| Distribución portable para x86_64 | Implementado y probado | Lanzador ELF en ruta con espacios y escritorio X11 de laboratorio. Arranque y copias probados además con núcleo de Arch en emulación, donde la comprobación de visión agotó su tiempo y la clasificación quedó inactiva. Sin instalación inicial, repositorios añadidos ni descargas al ejecutar. Requiere el entorno descrito en `EMPEZAR.md` |
| Flatpak para Linux x86_64 | Implementado, validación pendiente | Un archivo con modelos y CPU. Requiere Freedesktop 26.08 y Landlock. El gestor puede necesitar red para instalar el entorno. Sin acceso predeterminado a carpetas de medios. El lector se limita al origen exacto de solo lectura. El catálogo y la salida requieren permisos separados. Los ensayos anteriores tuvieron fallos visuales bajo emulación y cierres anómalos. Consulta `FLATPAK.md` y las pruebas de la compilación concreta |
| Debian 13 y Ubuntu 24.04 x86_64 | Implementado y probado | Alcance limitado a sus bibliotecas de ejecución en una raíz mínima para cada distribución, sobre kernel 6.18.64 con Xorg sintético. Se verificaron las siete copias de B por entorno. Escritorios completos, políticas propias de cada instalación y otras distribuciones · **Pendiente** |
| Windows x86_64 | Pendiente | Solo código experimental de aislamiento, validación de rutas del laboratorio y recuento en memoria. Comprobados 41 casos de rutas, diez asignaciones de unidad y datos sintéticos en Linux, la compilación cruzada reproducible y las importaciones del PE de prueba. Ejecución nativa en Windows · **Bloqueado** por ausencia del sistema. Interfaz, lectura segura, clasificación y copias en Windows sin implementar. No se entrega un ejecutable |
| Sesión Xwayland | Implementado y probado | Recorrido de extremo a extremo con Weston 14.0.2, Xwayland 24.1.6 con ventana raíz, pantalla virtual y servidor local. En una sesión KDE o GNOME con ventanas integradas · **No ejecutada**. No se incluye un cliente Wayland nativo. Apertura con doble clic en el escritorio específico del usuario · **No ejecutada** |
| Menú de aplicaciones | Implementado y probado | Alta voluntaria y retirada del fichero de escritorio exacto en un directorio de usuario preexistente. Se mantiene la carpeta portable en su ubicación. No se utilizó el menú real de una cuenta personal |
| Fuentes, dependencias, licencias, inventarios y empaquetado | Implementado y probado | Kit de reconstrucción, complemento de terceros, paquete de revisión de texto, SHA-256, cotejo de modelos, índices y componentes. Los pasos se describen en `COMPILAR.md` y `PROCEDENCIA.md` |
| Continuidad y documentación de desarrollo | Implementado y probado | Instrucciones bilingües en `AGENTS.md` y `GIT.md`, revisión local de los commits de `main`, guías iniciales, política para comunicar fallos sin datos personales, código, inventario SPDX, licencia GPL-3.0-o-posterior sin garantía e historial Git local. La continuidad se detalla en `CONTINUAR.md`. Hay instrucciones de construcción y matrices técnicas en español e inglés |
| Revisión de avisos externos | Pendiente | Cotejo local de una instantánea del rastreador público de Debian. Quedan 334 entradas abiertas y una sin determinar en paquetes fuente relacionados. No se conoce cuántas afectan al código distribuido. La revisión de otros componentes y la determinación individual de aplicabilidad siguen pendientes |
| Nombre, licencias y publicación | Pendiente | El nombre de trabajo requiere comprobación de marca. Se incluyen licencias, inventarios y fuentes correspondientes. Las obligaciones de distribución, los modelos, los códecs y el alcance legal requieren revisión antes de distribuir binarios |
| Publicación oficial y evaluación independiente de seguridad | Bloqueado | La autenticación de componentes externos es verificable dentro de los límites documentados. No otorga reconocimiento oficial al programa nuevo |

## Antes de considerar una colección irremplazable

La primera decisión es de confianza. Si se exige una distribución oficial de PenguinFrameSorter o una auditoría independiente terminada, no se cumple ese criterio. Conserva los archivos para revisión y deja el lanzador sin ejecutar.

Para una eventual validación se necesita un entorno de prueba de confianza, con discos locales y copias desechables independientes. Deben verificarse arranque y cierre, aislamiento efectivo, ausencia de sincronización, política de intercambio, opciones del escritorio, permisos, exclusiones, recuento B, metadatos por formato y controles de pérdida de espacio y reanudación. La prueba física de la GPU es independiente. No desactives protecciones del sistema para conseguir un resultado positivo. Mantén copias de seguridad verificadas y apartadas de cualquier ensayo.
