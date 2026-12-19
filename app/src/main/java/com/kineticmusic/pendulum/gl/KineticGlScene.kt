package com.kineticmusic.pendulum.gl

import android.opengl.GLES20.*
import com.kineticmusic.pendulum.music.*
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.*

/** Shared analytical geometry/glow. Three colored batches replace per-disc draws. */
internal class KineticGlScene {
    private val vertices=ByteBuffer.allocateDirect(12288*6*4).order(ByteOrder.nativeOrder()).asFloatBuffer()
    private val circle=FloatArray(50) { i ->
        val phi=(i/2)*Math.PI/12
        if(i%2==0) cos(phi).toFloat() else sin(phi).toFloat()
    }
    private val guides=FloatArray(12*65*2)
    private val xs=FloatArray(12);private val ys=FloatArray(12)
    private val strikes=FloatArray(12);private val colors=FloatArray(12*3)
    private var cachedPattern: AnimationPattern?=null
    private var cachedBalls=0
    private var program=0;private var vbo=0;private var pos=0;private var color=0
    private var scaleX=1f;private var scaleY=1f
    private val point=KineticPoint();private val anchor=KineticPoint()
    private var r=1f;private var g=1f;private var b=1f;private var alpha=1f
    private fun shader(type: Int,source: String): Int {
        val id=glCreateShader(type);glShaderSource(id,source);glCompileShader(id)
        val ok=IntArray(1);glGetShaderiv(id,GL_COMPILE_STATUS,ok,0)
        if(ok[0]==0) { val message=glGetShaderInfoLog(id);glDeleteShader(id);error(message) }
        return id
    }
    fun create() {
        val vs=shader(GL_VERTEX_SHADER,"attribute vec2 p; attribute vec4 c; varying mediump vec4 tint; void main(){gl_Position=vec4(p,0.0,1.0);tint=c;}")
        var fs=0
        try {
            fs=shader(GL_FRAGMENT_SHADER,"precision mediump float; varying mediump vec4 tint; void main(){gl_FragColor=tint;}")
            program=glCreateProgram();glAttachShader(program,vs);glAttachShader(program,fs);glLinkProgram(program)
            val ok=IntArray(1);glGetProgramiv(program,GL_LINK_STATUS,ok,0);check(ok[0]!=0)
        } finally { glDeleteShader(vs);if(fs!=0) glDeleteShader(fs) }
        pos=glGetAttribLocation(program,"p");color=glGetAttribLocation(program,"c")
        val ids=IntArray(1);glGenBuffers(1,ids,0);vbo=ids[0]
        glBindBuffer(GL_ARRAY_BUFFER,vbo);glBufferData(GL_ARRAY_BUFFER,vertices.capacity()*4,null,GL_DYNAMIC_DRAW)
        glBindBuffer(GL_ARRAY_BUFFER,0)
        glClearColor(0f,0f,0f,1f);glEnable(GL_BLEND);glBlendFunc(GL_SRC_ALPHA,GL_ONE)
    }
    fun resize(width: Int,height: Int) {
        glViewport(0,0,width,height)
        val aspect=width.toFloat()/height.coerceAtLeast(1)
        scaleY=min(1f,aspect)*.93f;scaleX=scaleY/aspect
    }
    private fun vertex(x: Float,y: Float) {
        vertices.put(x*scaleX);vertices.put(y*scaleY)
        vertices.put(r);vertices.put(g);vertices.put(b);vertices.put(alpha)
    }
    private fun tint(i: Int,a: Float) {
        r=colors[i*3];g=colors[i*3+1];b=colors[i*3+2];alpha=a
    }
    private fun disc(x: Float,y: Float,radius: Float,a: Float) {
        alpha=a
        for(j in 0 until 24) {
            vertex(x,y)
            vertex(x+radius*circle[j*2],y+radius*circle[j*2+1])
            vertex(x+radius*circle[j*2+2],y+radius*circle[j*2+3])
        }
    }
    fun render(c: Composition,time: Long,phase: (Int,Long)->Double,angle: (Int,Long)->Double,
        notes: ((Long,Long)->List<MusicEvent>)?=null) {
        glClear(GL_COLOR_BUFFER_BIT)
        if(program==0) return
        val pattern=AnimationPattern.resolve(c.pattern);val palette=ColorPalette.resolve(c.palette)
        if(cachedPattern!=pattern || cachedBalls!=c.balls) {
            for(i in 0 until c.balls) for(j in 0..64) {
                PatternGeometry.position(pattern,i,c.balls,j*4.0/64,point)
                val offset=(i*65+j)*2;guides[offset]=point.x.toFloat();guides[offset+1]=point.y.toFloat()
            }
            cachedPattern=pattern;cachedBalls=c.balls
        }
        val recent=if(c.arrangement!=null) notes?.invoke((time-140_000_000L).coerceAtLeast(0),time+1) ?: emptyList() else emptyList()
        for(i in 0 until c.balls) {
            val packed=palette.rgb(i,c.balls)
            colors[i*3]=((packed shr 16) and 255)/255f;colors[i*3+1]=((packed shr 8) and 255)/255f;colors[i*3+2]=(packed and 255)/255f
            PatternGeometry.position(pattern,i,c.balls,phase(i,time),point)
            xs[i]=point.x.toFloat();ys[i]=point.y.toFloat()
            var strike=if(c.arrangement==null) (1-abs(angle(i,time).toFloat())/.13f).coerceIn(0f,1f) else 0f
            if(c.arrangement!=null) for(event in recent) if(event.ballIndex==i)
                strike=max(strike,(1-(time-event.timeNanos)/140_000_000f).coerceIn(0f,1f))
            strikes[i]=strike
        }
        val intensity=c.intensity/100f
        vertices.clear()
        for(i in 0 until c.balls) {
            tint(i,.085f*intensity)
            for(j in 0 until 64) {
                val offset=(i*65+j)*2
                vertex(guides[offset],guides[offset+1]);vertex(guides[offset+2],guides[offset+3])
            }
            if(PatternGeometry.hasRod(pattern)) {
                PatternGeometry.anchor(pattern,i,anchor);tint(i,.5f)
                vertex(anchor.x.toFloat(),anchor.y.toFloat());vertex(xs[i],ys[i])
            }
        }
        val guideCount=vertices.position()/6
        for(i in 0 until c.balls) for(band in 0..3) {
            tint(i,(.09f+band*.10f)*intensity)
            var lastX=0f;var lastY=0f
            for(j in 0..8) {
                val ago=(32-band*8-j)*18_000_000L
                PatternGeometry.position(pattern,i,c.balls,phase(i,(time-ago).coerceAtLeast(0)),point)
                val x=point.x.toFloat();val y=point.y.toFloat()
                if(j>0) { vertex(lastX,lastY);vertex(x,y) }
                lastX=x;lastY=y
            }
        }
        val lineCount=vertices.position()/6
        for(i in 0 until c.balls) {
            val x=xs[i];val y=ys[i];tint(i,1f)
            if(PatternGeometry.hasRod(pattern)) {
                PatternGeometry.anchor(pattern,i,anchor);disc(anchor.x.toFloat(),anchor.y.toFloat(),.008f,.6f)
            }
            disc(x,y,.135f,(.035f+.025f*strikes[i])*intensity)
            if(c.arrangement!=null && strikes[i]>0) disc(x,y,.18f,.12f*strikes[i]*intensity)
            disc(x,y,.102f,.065f*intensity);disc(x,y,.075f,.13f*intensity);disc(x,y,.047f,.95f)
            r=1f;g=.96f;b=1f
            disc(x-.008f,y+.012f,.024f,.86f);disc(x-.013f,y+.020f,.010f,1f)
        }
        val count=vertices.position()/6
        vertices.flip()
        glUseProgram(program);glBindBuffer(GL_ARRAY_BUFFER,vbo)
        glBufferSubData(GL_ARRAY_BUFFER,0,count*24,vertices)
        glEnableVertexAttribArray(pos);glEnableVertexAttribArray(color)
        glVertexAttribPointer(pos,2,GL_FLOAT,false,24,0);glVertexAttribPointer(color,4,GL_FLOAT,false,24,8)
        glLineWidth(1f);glDrawArrays(GL_LINES,0,guideCount)
        glLineWidth(2f);glDrawArrays(GL_LINES,guideCount,lineCount-guideCount)
        glDrawArrays(GL_TRIANGLES,lineCount,count-lineCount)
        glBindBuffer(GL_ARRAY_BUFFER,0)
    }
    fun release() {
        if(vbo!=0) glDeleteBuffers(1,intArrayOf(vbo),0)
        if(program!=0) glDeleteProgram(program)
        vbo=0;program=0
    }
}
