package pe.uni.spherecapture

/**
 * Patrón de captura. Para cambiarlo, edita [DEFAULT_ROWS] o los parámetros de [CaptureConfig].
 *
 * Con la cámara principal del Xiaomi 12 Lite en vertical (~52° de ancho x ~68° de alto):
 *  - horizonte cada 30°  -> ~40 % de solape horizontal
 *  - filas de ±45° cada 45° (a 45° de altura el ancho efectivo crece ~1/cos45)
 *  - entre filas (45° de separación con ~68° de alto) -> ~35 % de solape vertical
 */
data class Row(val pitch: Double, val count: Int, val yawOffset: Double = 0.0)

val DEFAULT_ROWS = listOf(
    Row(pitch = 0.0, count = 12),
    Row(pitch = 45.0, count = 8, yawOffset = 22.5),
    Row(pitch = -45.0, count = 8, yawOffset = 22.5),
    Row(pitch = 90.0, count = 1),
    Row(pitch = -90.0, count = 1),
)

/** Más solape (~55 % en el horizonte): para paredes lisas o lugares con poca textura. */
val DENSE_ROWS = listOf(
    Row(pitch = 0.0, count = 16),
    Row(pitch = 45.0, count = 10, yawOffset = 18.0),
    Row(pitch = -45.0, count = 10, yawOffset = 18.0),
    Row(pitch = 90.0, count = 1),
    Row(pitch = -90.0, count = 1),
)

/**
 * Gran angular (zoom 0.6x). En el 12 Lite la principal mide 58.8° x 73.8° (vertical); a 0.6x queda
 * ~86° x 103°: horizonte cada 45° (~48 % de solape) y filas de ±50° cada 60°.
 */
val WIDE_ROWS = listOf(
    Row(pitch = 0.0, count = 8),
    Row(pitch = 50.0, count = 6, yawOffset = 30.0),
    Row(pitch = -50.0, count = 6, yawOffset = 30.0),
    Row(pitch = 90.0, count = 1),
    Row(pitch = -90.0, count = 1),
)

enum class Pattern(val label: String, val detail: String, val rows: List<Row>, val zoom: Float) {
    STANDARD(
        "Principal 1x · 30 fotos",
        "La mejor nitidez y la mejor calidad con poca luz. ~2 min.",
        DEFAULT_ROWS, 1.0f,
    ),
    DENSE(
        "Principal 1x denso · 38 fotos",
        "Más solape: paredes lisas, techos blancos, poca textura.",
        DENSE_ROWS, 1.0f,
    ),
    WIDE(
        "Gran angular 0.6x · 22 fotos",
        "Más rápido y con menos costuras en cuartos pequeños; algo menos nítido y peor de noche.",
        WIDE_ROWS, 0.6f,
    ),
}

data class CaptureConfig(
    val rows: List<Row> = DEFAULT_ROWS,
    /** Tolerancia de alineación en grados. */
    val toleranceDeg: Double = 3.0,
    /** Tiempo que hay que mantenerse alineado antes del disparo. */
    val holdMs: Long = 500,
    /** Calidad JPEG de las fotos guardadas. */
    val jpegQuality: Int = 95,
)

data class Target(
    /** 1..N, también define el nombre del archivo img_XX.jpg */
    val index: Int,
    val yaw: Double,
    val pitch: Double,
    val rowName: String,
) {
    val fileName: String get() = "img_%02d.jpg".format(index)
    val direction: Vec3 get() = directionOf(yaw, pitch)
    val isPole: Boolean get() = kotlin.math.abs(pitch) >= 89.0
}

fun buildTargets(rows: List<Row>): List<Target> {
    val out = mutableListOf<Target>()
    var idx = 1
    for (row in rows) {
        val name = when {
            row.pitch >= 89.0 -> "cénit"
            row.pitch <= -89.0 -> "nadir"
            row.pitch == 0.0 -> "horizonte"
            row.pitch > 0 -> "superior"
            else -> "inferior"
        }
        val step = 360.0 / row.count
        for (k in 0 until row.count) {
            val yaw = if (row.count == 1) 0.0 else wrapDeg(row.yawOffset + k * step)
            out += Target(idx++, yaw, row.pitch, name)
        }
    }
    return out
}
