package com.kineticmusic.pendulum.video

import android.graphics.*
import android.opengl.GLES20.*
import android.opengl.GLUtils
import java.nio.ByteBuffer
import java.nio.ByteOrder

/** R7 Pendulum Gate watermark; platform Canvas/typeface, no external assets.
 * This decoration is shared by encoded Composer, Hand and Face video only.
 * Scene palettes, camera pixels, timing, bounds and export profiles are separate.
 */
internal class ExportSignature {
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    private val typeface=Typeface.create("sans-serif-medium",Typeface.NORMAL)
    // Same first-party silhouette/colors as the owner-approved R7 SVG master.
    // Paths and shaders are allocated once, never in a camera frame callback.
    private val gate=Path().apply {
        moveTo(136f,368f);lineTo(212f,148f);quadTo(224f,114f,256f,114f)
        quadTo(288f,114f,300f,148f);lineTo(376f,368f)
    }
    private val swing=Path().apply { moveTo(182f,309f);quadTo(224f,373f,305f,350f) }
    private val echo=Path().apply { moveTo(169f,337f);quadTo(220f,403f,313f,373f) }
    private val frameColor=LinearGradient(160f,356f,344f,150f,
        intArrayOf(0xFF6035BF.toInt(),VIOLET,LILAC,VIOLET),floatArrayOf(0f,.46f,.72f,1f),Shader.TileMode.CLAMP)
    private val armColor=LinearGradient(256f,166f,310f,292f,0xFFFCFAFF.toInt(),CYAN,Shader.TileMode.CLAMP)
    private val bobColor=RadialGradient(297f,280f,43f,
        intArrayOf(0xFFE4FFFF.toInt(),CYAN,0xFF16519C.toInt()),floatArrayOf(0f,.6f,1f),Shader.TileMode.CLAMP)
    // Lilac text has sufficient contrast on the translucent black plate, including
    // over a bright camera frame. Deeper violet remains in the mark/accent bars.
    private val wordColor=LinearGradient(60f,0f,194f,0f,
        intArrayOf(LILAC,LILAC,CYAN),floatArrayOf(0f,.45f,1f),Shader.TileMode.CLAMP)
    fun bounds(width: Float,height: Float,oppositeCorner: Boolean=false): RectF {
        val w=width*.36f;val h=width*.078f;val inset=width*.035f
        val left=if(oppositeCorner) inset else width-inset-w
        val bottom=height-maxOf(inset,height*.045f)
        return RectF(left,bottom-h,left+w,bottom)
    }
    fun draw(canvas: Canvas,width: Float,height: Float,oppositeCorner: Boolean=false) =
        drawIn(canvas,bounds(width,height,oppositeCorner))
    fun drawIn(canvas: Canvas,rect: RectF) {
        canvas.save();canvas.translate(rect.left,rect.top);canvas.scale(rect.width()/256,rect.height()/56)
        paint.shader=null;paint.alpha=255;paint.style=Paint.Style.FILL;paint.color=0xD9000000.toInt()
        canvas.drawRoundRect(0f,0f,256f,56f,14f,14f,paint)
        canvas.save();canvas.translate(-2f,-4f);canvas.scale(.125f,.125f)
        paint.style=Paint.Style.STROKE;paint.strokeCap=Paint.Cap.ROUND
        paint.color=Color.WHITE;paint.shader=frameColor;paint.strokeWidth=28f;canvas.drawPath(gate,paint)
        paint.shader=null;paint.color=VIOLET;paint.strokeWidth=10f;canvas.drawLine(164f,390f,348f,390f,paint)
        paint.color=LILAC;paint.strokeWidth=8f;canvas.drawPath(swing,paint)
        paint.alpha=166;paint.strokeWidth=4f;canvas.drawPath(echo,paint);paint.alpha=255
        paint.color=Color.WHITE;paint.shader=armColor;paint.strokeWidth=14f;canvas.drawLine(256f,166f,310f,292f,paint)
        paint.shader=null;paint.style=Paint.Style.FILL;paint.color=0xFFFCFAFF.toInt();canvas.drawCircle(256f,166f,16f,paint)
        paint.color=VIOLET;canvas.drawCircle(256f,166f,6f,paint)
        paint.color=Color.WHITE;paint.shader=bobColor;canvas.drawCircle(310f,292f,38f,paint)
        paint.shader=null;paint.style=Paint.Style.STROKE;paint.color=0xFFB4F9FF.toInt();paint.strokeWidth=2f
        canvas.drawCircle(310f,292f,38f,paint);canvas.restore()
        paint.style=Paint.Style.FILL;paint.color=Color.WHITE;paint.shader=wordColor
        paint.typeface=typeface;paint.textSize=19f;paint.letterSpacingCompat()
        // Keep the existing plate/icon/baseline; fit the complete current title.
        paint.textScaleX=minOf(1f,184f/paint.measureText("Kinetic: Pendulum Music"))
        canvas.drawText("Kinetic: Pendulum Music",60f,33f,paint)
        paint.shader=null;paint.color=VIOLET;canvas.drawRoundRect(61f,40f,75f,42f,1f,1f,paint)
        paint.color=LILAC;canvas.drawRoundRect(79f,40f,93f,42f,1f,1f,paint)
        paint.color=CYAN;canvas.drawRoundRect(97f,40f,118f,42f,1f,1f,paint)
        canvas.restore()
    }
    // Canvas Paint uses textScaleX rather than TextPaint letter spacing; keep typography predictable.
    private fun Paint.letterSpacingCompat() { textScaleX=1f }
    private companion object {
        const val VIOLET=0xFF8854FF.toInt()
        const val LILAC=0xFFB779FF.toInt()
        const val CYAN=0xFF19F1FF.toInt()
    }
}

/** Tiny immutable Canvas signature uploaded once into Composer's existing encoder EGL context. */
internal class GlExportSignature {
    private var program=0;private var texture=0;private var vbo=0;private var position=0;private var uv=0
    fun create(width: Int,height: Int) {
        fun shader(type: Int,source: String): Int {
            val id=glCreateShader(type);glShaderSource(id,source);glCompileShader(id)
            val ok=IntArray(1);glGetShaderiv(id,GL_COMPILE_STATUS,ok,0)
            check(ok[0]!=0) { glGetShaderInfoLog(id) };return id
        }
        val vs=shader(GL_VERTEX_SHADER,"attribute vec2 p;attribute vec2 u;varying vec2 t;void main(){gl_Position=vec4(p,0.,1.);t=u;}")
        val fs=shader(GL_FRAGMENT_SHADER,"precision mediump float;varying vec2 t;uniform sampler2D s;void main(){gl_FragColor=texture2D(s,t);}")
        try {
            program=glCreateProgram();glAttachShader(program,vs);glAttachShader(program,fs);glLinkProgram(program)
            val ok=IntArray(1);glGetProgramiv(program,GL_LINK_STATUS,ok,0);check(ok[0]!=0) { glGetProgramInfoLog(program) }
        } finally { glDeleteShader(vs);glDeleteShader(fs) }
        position=glGetAttribLocation(program,"p");uv=glGetAttribLocation(program,"u")
        val signature=ExportSignature();val rect=signature.bounds(width.toFloat(),height.toFloat())
        val left=rect.left*2/width-1;val right=rect.right*2/width-1
        val top=1-rect.top*2/height;val bottom=1-rect.bottom*2/height
        val vertices=floatArrayOf(left,top,0f,0f,left,bottom,0f,1f,right,top,1f,0f,right,bottom,1f,1f)
        val buffer=ByteBuffer.allocateDirect(vertices.size*4).order(ByteOrder.nativeOrder()).asFloatBuffer().put(vertices).apply { flip() }
        val ids=IntArray(1);glGenBuffers(1,ids,0);vbo=ids[0];glBindBuffer(GL_ARRAY_BUFFER,vbo)
        glBufferData(GL_ARRAY_BUFFER,vertices.size*4,buffer,GL_STATIC_DRAW);glBindBuffer(GL_ARRAY_BUFFER,0)
        glGenTextures(1,ids,0);texture=ids[0];glBindTexture(GL_TEXTURE_2D,texture)
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE)
        val bitmap=Bitmap.createBitmap(512,112,Bitmap.Config.ARGB_8888)
        signature.drawIn(Canvas(bitmap),RectF(0f,0f,512f,112f));GLUtils.texImage2D(GL_TEXTURE_2D,0,bitmap,0);bitmap.recycle()
        glBindTexture(GL_TEXTURE_2D,0)
    }
    fun draw() {
        glUseProgram(program);glActiveTexture(GL_TEXTURE0);glBindTexture(GL_TEXTURE_2D,texture)
        glUniform1i(glGetUniformLocation(program,"s"),0);glBindBuffer(GL_ARRAY_BUFFER,vbo)
        glEnableVertexAttribArray(position);glEnableVertexAttribArray(uv)
        glVertexAttribPointer(position,2,GL_FLOAT,false,16,0);glVertexAttribPointer(uv,2,GL_FLOAT,false,16,8)
        glEnable(GL_BLEND);glBlendFunc(GL_ONE,GL_ONE_MINUS_SRC_ALPHA)
        glDrawArrays(GL_TRIANGLE_STRIP,0,4)
        glBindBuffer(GL_ARRAY_BUFFER,0);glBindTexture(GL_TEXTURE_2D,0)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE) // Restore the shared scene's additive plasma blend.
    }
    fun release() {
        if(texture!=0) glDeleteTextures(1,intArrayOf(texture),0)
        if(vbo!=0) glDeleteBuffers(1,intArrayOf(vbo),0)
        if(program!=0) glDeleteProgram(program)
        texture=0;vbo=0;program=0
    }
}
