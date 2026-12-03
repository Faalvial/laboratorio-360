// Puntos de interés de cada estación. x e y se miden en las panorámicas de 4096 × 2048.
// tipo 'modelo': abre la ficha de objetos.json con el modelo .glb y sus fotos reales.
// tipo 'foto': abre una o varias fotos singulares con acercamiento.

export const fotos = {
  'balanza': { titulo: 'Balanza electrónica', texto: 'Balanza sobre la mesa de trabajo, conectada a la red.' },
  'bidon-agua-destilada': { titulo: 'Bidón de agua destilada', texto: 'Bidón rotulado de 20 L con caño de salida.' },
  'botiquin': { titulo: 'Botiquín de primeros auxilios', texto: 'Gabinete blanco junto a la ducha de emergencia.' },
  'campana-extractora': {
    titulo: 'Campana extractora',
    texto: 'Zona de trabajo con extracción para manipular reactivos que desprenden vapores.',
  },
  'comunicados': {
    titulo: 'Comunicados del laboratorio',
    texto: 'Avisos sobre el préstamo de materiales, reactivos y equipos.',
  },
  'ducha-botiquin-extintor': {
    titulo: 'Zona de emergencia',
    texto: 'La ducha, el lavaojos, el botiquín y un extintor están juntos y señalizados.',
  },
  'ducha-emergencia': { titulo: 'Ducha de emergencia', texto: 'Regadera con asa amarilla para lavar el cuerpo ante una salpicadura.' },
  'equipo-cubierto': {
    titulo: 'Equipo protegido',
    texto: 'Equipo cubierto con plástico sobre la mesa de trabajo, cerca del almacén.',
  },
  'equipo-cubierto-etiqueta': { titulo: 'Etiqueta del equipo', texto: 'Placa del fabricante con el modelo y los datos eléctricos.' },
  'equipo-cubierto-mesa': { titulo: 'Equipo sobre la mesa', texto: 'Vista lateral del equipo protegido.' },
  'estufa-inox': { titulo: 'Estufa de secado', texto: 'Estufa de acero inoxidable sobre el mostrador.' },
  'extintor': { titulo: 'Extintor de CO₂', texto: 'Extintor colgado en la pared, con su etiqueta de uso.' },
  'horarios-almacen': {
    titulo: 'Horarios en la puerta del almacén',
    texto: 'Cuadros de horarios y avisos pegados en el vidrio.',
  },
  'incubadora-fisher': { titulo: 'Estufa Fisher Scientific', texto: 'Estufa con panel de control digital en la parte inferior.' },
  'lavadero': { titulo: 'Lavadero doble', texto: 'Dos pozas de acero con dispensador de jabón al centro.' },
  'lavadero-grifos': { titulo: 'Grifos del lavadero', texto: 'Grifos de cuello alto para lavar material de vidrio.' },
  'lavaojos': { titulo: 'Lavaojos', texto: 'Al empujar la paleta PUSH salen dos chorros suaves para lavar los ojos.' },
  'letrero-sala-1': {
    titulo: 'Sala 1',
    texto: 'Letrero de la entrada: Laboratorio de Química Analítica e Instrumental N.° 33-R.',
  },
  'letrero-sala-balanzas': {
    titulo: 'Sala de balanzas',
    texto: 'Letrero de la sala de balanzas y medidas potenciométricas.',
  },
  'luz-emergencia': { titulo: 'Luz de emergencia', texto: 'Equipo de dos lámparas sobre la tabla periódica.' },
  'periodico-mural': {
    titulo: 'Periódico mural',
    texto: 'Afiches de seguridad y avisos del laboratorio junto a la pizarra.',
  },
  'pictogramas-sga': {
    titulo: 'Pictogramas de peligro',
    texto: 'Cartel con los pictogramas del Sistema Globalmente Armonizado para identificar reactivos peligrosos.',
  },
  'puerta-almacen': { titulo: 'Almacén general', texto: 'Puerta de vidrio del almacén de materiales y reactivos.' },
  'puerta-senales-exterior': {
    titulo: 'Señales de la puerta',
    texto: 'Uso obligatorio de cubrebocas, protección ocular y control de temperatura.',
  },
  'puerta-senales-interior': {
    titulo: 'Señales de ingreso',
    texto: 'Prohibido fumar, distancia social, uso obligatorio de guantes y de bata.',
  },
  'purificador-desecadores': {
    titulo: 'Mesa del purificador',
    texto: 'Purificador de agua, bidón y desecadores de vidrio junto a la ventana.',
  },
  'refrigeradora-abierta': { titulo: 'Refrigeradora abierta', texto: 'Reactivos ordenados en las repisas y las puertas.' },
  'refrigeradora-abierta-lateral': { titulo: 'Interior de la refrigeradora', texto: 'Vista lateral de las repisas.' },
  'refrigeradora-acero': {
    titulo: 'Refrigeradora de acero',
    texto: 'Segunda refrigeradora, con dispensador, junto a equipos embalados.',
  },
  'refrigeradora-cerrada': { titulo: 'Refrigeradora de reactivos', texto: 'Refrigeradora de dos puertas cerrada.' },
  'senales-columna': {
    titulo: 'Señales de la columna',
    texto: 'Aforo máximo, zona segura en caso de sismo, prohibido fumar y desinfección del lugar de trabajo.',
  },
  'senales-normas': {
    titulo: 'Normas de convivencia',
    texto: 'Prohibido el contacto físico, respetar la distancia y usar cubrebocas. Prohibido fumar.',
  },
  'tablero-extintor': {
    titulo: 'Tablero y extintor',
    texto: 'Tablero eléctrico con señal de riesgo eléctrico y el extintor debajo.',
  },
  'tablero-laboratorio': {
    titulo: 'Tablero eléctrico',
    texto: 'Interruptores del laboratorio con la señal de riesgo eléctrico.',
  },
  'tablero-pasillo': { titulo: 'Tablero del pasillo', texto: 'Tablero eléctrico con la señal de riesgo eléctrico.' },
  'tomacorrientes-parada': {
    titulo: 'Tomacorrientes y botones',
    texto: 'Tomacorrientes con botones de encendido (verde) y apagado (rojo) bajo la campana.',
  },
};

export const puntos = {
  puerta: [
    { tipo: 'foto', pos: [1415, 1020], fotos: ['tablero-pasillo'] },
    { tipo: 'foto', pos: [3770, 990], fotos: ['puerta-senales-exterior'] },
    { tipo: 'foto', pos: [3900, 680], fotos: ['letrero-sala-1'] },
  ],
  refrigeradora: [
    { tipo: 'modelo', pos: [628, 1110], modelo: 'extintor', fotos: ['extintor', 'tablero-extintor'] },
    { tipo: 'foto', pos: [552, 1025], fotos: ['tablero-laboratorio', 'tablero-extintor'] },
    { tipo: 'modelo', pos: [580, 765], modelo: 'luz_emergencia', fotos: ['luz-emergencia'] },
    {
      tipo: 'modelo', pos: [2540, 1100], modelo: 'refrigeradora',
      fotos: ['refrigeradora-cerrada', 'refrigeradora-abierta', 'refrigeradora-abierta-lateral'],
    },
    { tipo: 'foto', pos: [2800, 1150], fotos: ['refrigeradora-acero'] },
    { tipo: 'foto', pos: [3225, 870], fotos: ['letrero-sala-balanzas'] },
    { tipo: 'foto', pos: [3890, 1000], fotos: ['puerta-senales-interior'] },
  ],
  centro: [
    { tipo: 'modelo', pos: [2650, 1310], modelo: 'balanza', fotos: ['balanza'] },
  ],
  columna: [
    { tipo: 'modelo', pos: [369, 1310], modelo: 'balanza', fotos: ['balanza'] },
    { tipo: 'foto', pos: [3030, 860], fotos: ['senales-columna'] },
  ],
  campana: [
    { tipo: 'modelo', pos: [800, 1380], modelo: 'lavadero', fotos: ['lavadero', 'lavadero-grifos'] },
    {
      tipo: 'modelo', pos: [1282, 1085], modelo: 'lavaojos',
      fotos: ['lavaojos', 'ducha-emergencia', 'ducha-botiquin-extintor'],
    },
    { tipo: 'modelo', pos: [1330, 975], modelo: 'botiquin', fotos: ['botiquin', 'ducha-botiquin-extintor'] },
    { tipo: 'modelo', pos: [1495, 1140], modelo: 'bidon_agua', fotos: ['bidon-agua-destilada'] },
    { tipo: 'foto', pos: [1900, 900], fotos: ['campana-extractora'] },
    { tipo: 'foto', pos: [1925, 1330], fotos: ['tomacorrientes-parada'] },
    { tipo: 'foto', pos: [2490, 930], fotos: ['senales-normas'] },
    { tipo: 'pictogramas', pos: [3640, 600], fotos: ['pictogramas-sga'] },
  ],
  almacen: [
    { tipo: 'foto', pos: [1080, 1060], fotos: ['periodico-mural'] },
    { tipo: 'foto', pos: [1200, 830], fotos: ['comunicados'] },
    { tipo: 'foto', pos: [1720, 980], fotos: ['puerta-almacen'] },
    { tipo: 'foto', pos: [1925, 1110], fotos: ['horarios-almacen'] },
    {
      tipo: 'foto', pos: [3420, 1300],
      fotos: ['equipo-cubierto', 'equipo-cubierto-etiqueta', 'equipo-cubierto-mesa'],
    },
  ],
  estufa: [
    { tipo: 'foto', pos: [2890, 1000], fotos: ['purificador-desecadores'] },
    { tipo: 'modelo', pos: [3164, 1116], modelo: 'desecador', fotos: ['purificador-desecadores'] },
    { tipo: 'modelo', pos: [3389, 1075], modelo: 'estufa_inox', fotos: ['estufa-inox'] },
    { tipo: 'modelo', pos: [3543, 1034], modelo: 'incubadora_fisher', fotos: ['incubadora-fisher'] },
  ],
};

// Objetos que también se distinguen desde otras estaciones (con las panorámicas en HD).
// Abren la misma ficha o foto que en su estación; «Ver en su lugar» solo aparece en la propia.
const PLANTILLAS = {
  extintor: { tipo: 'modelo', modelo: 'extintor', fotos: ['extintor', 'tablero-extintor'] },
  luz: { tipo: 'modelo', modelo: 'luz_emergencia', fotos: ['luz-emergencia'] },
  refrigeradora: {
    tipo: 'modelo', modelo: 'refrigeradora',
    fotos: ['refrigeradora-cerrada', 'refrigeradora-abierta', 'refrigeradora-abierta-lateral'],
  },
  balanza: { tipo: 'modelo', modelo: 'balanza', fotos: ['balanza'] },
  lavaojos: { tipo: 'modelo', modelo: 'lavaojos', fotos: ['ducha-emergencia', 'lavaojos', 'ducha-botiquin-extintor'] },
  botiquin: { tipo: 'modelo', modelo: 'botiquin', fotos: ['botiquin', 'ducha-botiquin-extintor'] },
  bidon: { tipo: 'modelo', modelo: 'bidon_agua', fotos: ['bidon-agua-destilada'] },
  estufaInox: { tipo: 'modelo', modelo: 'estufa_inox', fotos: ['estufa-inox'] },
  incubadora: { tipo: 'modelo', modelo: 'incubadora_fisher', fotos: ['incubadora-fisher'] },
  pictogramas: { tipo: 'pictogramas', fotos: ['pictogramas-sga'] },
  campana: { tipo: 'foto', fotos: ['campana-extractora'] },
  tomacorrientes: { tipo: 'foto', fotos: ['tomacorrientes-parada'] },
  normas: { tipo: 'foto', fotos: ['senales-normas'] },
  mural: { tipo: 'foto', fotos: ['periodico-mural'] },
  almacen: { tipo: 'foto', fotos: ['puerta-almacen'] },
  columna: { tipo: 'foto', fotos: ['senales-columna'] },
  purificador: { tipo: 'foto', fotos: ['purificador-desecadores'] },
  acero: { tipo: 'foto', fotos: ['refrigeradora-acero'] },
  ingreso: { tipo: 'foto', fotos: ['puerta-senales-interior'] },
  tablero: { tipo: 'foto', fotos: ['tablero-laboratorio', 'tablero-extintor'] },
};
const A_DISTANCIA = {
  puerta: [['refrigeradora', 150, 1072]],
  refrigeradora: [
    ['lavaojos', 697, 1104], ['botiquin', 737, 1001], ['pictogramas', 1071, 905],
    ['almacen', 1260, 1001], ['columna', 1626, 954], ['purificador', 2395, 1001],
  ],
  centro: [
    ['extintor', 10, 1100], ['lavaojos', 114, 1103], ['botiquin', 205, 1009], ['bidon', 254, 1088],
    ['campana', 347, 914], ['normas', 543, 1000], ['pictogramas', 803, 843], ['mural', 921, 1017],
    ['almacen', 1150, 1025], ['columna', 1945, 914], ['purificador', 2835, 993],
    ['estufaInox', 3005, 1013], ['refrigeradora', 3198, 1032], ['acero', 3316, 1056],
    ['ingreso', 3694, 1001], ['luz', 4040, 847], ['tablero', 4044, 1021],
  ],
  columna: [
    ['estufaInox', 79, 1048], ['incubadora', 138, 1037], ['refrigeradora', 284, 1072],
    ['acero', 390, 1064], ['ingreso', 662, 1025], ['luz', 941, 883], ['tablero', 945, 1017],
    ['extintor', 989, 1084], ['lavaojos', 1075, 1084], ['botiquin', 1146, 1001], ['bidon', 1193, 1052],
    ['campana', 1260, 930], ['normas', 1441, 989], ['pictogramas', 1638, 828], ['mural', 1733, 977],
    ['almacen', 1914, 1001], ['purificador', 4005, 1033],
  ],
  campana: [
    ['columna', 228, 985], ['balanza', 492, 1104], ['purificador', 630, 1017], ['estufaInox', 737, 1044],
    ['refrigeradora', 796, 1040], ['acero', 874, 1040], ['ingreso', 1118, 1001], ['luz', 1181, 820],
    ['extintor', 1209, 1103], ['mural', 3757, 1001], ['almacen', 3860, 1033],
  ],
  almacen: [
    ['ingreso', 228, 1009], ['luz', 398, 899], ['extintor', 433, 1056], ['lavaojos', 473, 926],
    ['botiquin', 563, 1005], ['bidon', 622, 1056], ['campana', 756, 970], ['tomacorrientes', 776, 1111],
    ['pictogramas', 992, 741], ['columna', 3489, 907], ['purificador', 3765, 1001],
    ['estufaInox', 3887, 1021], ['balanza', 3927, 1103], ['incubadora', 3935, 1017],
    ['refrigeradora', 4009, 1033],
  ],
  estufa: [
    ['ingreso', 142, 1001], ['luz', 418, 918], ['extintor', 447, 1052], ['lavaojos', 500, 1010],
    ['campana', 599, 1001], ['pictogramas', 811, 938], ['mural', 874, 1001],
    ['almacen', 969, 1009], ['refrigeradora', 4025, 1174],
  ],
};
for (const [estacion, lista] of Object.entries(A_DISTANCIA)) {
  for (const [plantilla, x, y] of lista) {
    puntos[estacion].push({ ...PLANTILLAS[plantilla], pos: [x, y], aDistancia: true });
  }
}

// Dónde va cada modelo al usar «Ver en su lugar». base: píxel del borde inferior frontal del
// equipo en la panorámica. altura: metros sobre el piso donde se apoya (0 = piso, 0,9 = mesa).
// suelo: fila del piso justo debajo, para equipos colgados en la pared (calcula la altura sola).
// giro: grados extra si el frente del equipo no mira a la cámara.
const LUGARES = {
  'refrigeradora/refrigeradora': { base: [2560, 1370], altura: 0 },
  'refrigeradora/extintor': { base: [625, 1171], suelo: 1361 },
  'refrigeradora/luz_emergencia': { base: [580, 782], suelo: 1351 },
  'centro/balanza': { base: [2652, 1351], altura: 0.9 },
  'columna/balanza': { base: [369, 1310], altura: 0.9 },
  'campana/lavadero': { base: [800, 1640], altura: 0 },
  'campana/lavaojos': { base: [1290, 1351], altura: 0 },
  'campana/botiquin': { base: [1331, 1064], suelo: 1341 },
  'campana/bidon_agua': { base: [1495, 1212], suelo: 1392 },
  'estufa/desecador': { base: [3164, 1157], altura: 0.9 },
  'estufa/estufa_inox': { base: [3389, 1171], altura: 0.9 },
  'estufa/incubadora_fisher': { base: [3543, 1171], altura: 0.9 },
};
for (const [estacion, lista] of Object.entries(puntos)) {
  for (const punto of lista) {
    if (punto.tipo === 'modelo' && !punto.aDistancia) punto.lugar = LUGARES[`${estacion}/${punto.modelo}`];
  }
}
