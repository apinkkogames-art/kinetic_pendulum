package com.kineticmusic.pendulum

import android.opengl.EGL14.*
import android.opengl.EGLConfig
import android.opengl.GLES20.*
import com.kineticmusic.pendulum.gl.KineticGlScene
import com.kineticmusic.pendulum.music.*
import org.json.JSONArray
import org.json.JSONObject
import java.nio.ByteBuffer
import java.security.MessageDigest

/** Actual GLES2 pbuffer/readback, all unchanged formulas through the new batcher. */
internal object GlCatalogCheck {
    fun run(): JSONObject {
        val display=eglGetDisplay(EGL_DEFAULT_DISPLAY)
        check(eglInitialize(display,IntArray(2),0,IntArray(2),0))
        val configs=arrayOfNulls<EGLConfig>(1);val count=IntArray(1)
        check(eglChooseConfig(display,intArrayOf(EGL_RENDERABLE_TYPE,EGL_OPENGL_ES2_BIT,EGL_SURFACE_TYPE,EGL_PBUFFER_BIT,
            EGL_RED_SIZE,8,EGL_GREEN_SIZE,8,EGL_BLUE_SIZE,8,EGL_ALPHA_SIZE,8,EGL_NONE),0,configs,0,1,count,0) && count[0]>0)
        val context=eglCreateContext(display,configs[0],EGL_NO_CONTEXT,intArrayOf(EGL_CONTEXT_CLIENT_VERSION,2,EGL_NONE),0)
        val surface=eglCreatePbufferSurface(display,configs[0],intArrayOf(EGL_WIDTH,256,EGL_HEIGHT,256,EGL_NONE),0)
        val scene=KineticGlScene()
        try {
            check(eglMakeCurrent(display,surface,surface,context))
            val result=JSONObject().put("renderer",glGetString(GL_RENDERER));val cases=JSONArray()
            scene.create();scene.resize(256,256)
            val pixels=ByteBuffer.allocateDirect(256*256*4);val bytes=ByteArray(pixels.capacity())
            val configsToDraw=AnimationPattern.entries.map { Composition(pattern=it.id,balls=12,intensity=100) }+
                ColorPalette.entries.map { Composition(pattern="flower",balls=12,palette=it.id,intensity=100) }
            for(c in configsToDraw) {
                val phase=PhaseSnapshot(c)
                scene.render(c,4_321_000_000L,phase::phase,phase::angle,phase::events)
                pixels.clear();glReadPixels(0,0,256,256,GL_RGBA,GL_UNSIGNED_BYTE,pixels)
                check(glGetError()==GL_NO_ERROR) { "GL error: ${c.pattern}/${c.palette}" }
                pixels.position(0);pixels.get(bytes)
                val lit=(0 until 256*256).count { i -> (bytes[i*4].toInt() and 255)+(bytes[i*4+1].toInt() and 255)+(bytes[i*4+2].toInt() and 255)>12 }
                check(lit>100) { "Empty GL scene ${c.pattern}" }
                for(i in listOf(0,255,255*256,256*256-1)) check(bytes[i*4]==0.toByte() && bytes[i*4+1]==0.toByte() && bytes[i*4+2]==0.toByte())
                cases.put(JSONObject().put("pattern",c.pattern).put("palette",c.palette).put("litPixels",lit)
                    .put("rgbaSha256",MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }))
            }
            // Recreate resources under the same context, verifying release/rebuild.
            scene.release();scene.create();scene.resize(256,256)
            val c=Composition();val phase=PhaseSnapshot(c);scene.render(c,0,phase::phase,phase::angle)
            check(glGetError()==GL_NO_ERROR)
            return result.put("cases",cases).put("patterns",AnimationPattern.entries.size).put("palettes",ColorPalette.entries.size)
                .put("resourceRecreate",true).put("status","PASS_EXECUTED_GLES_ASSERTIONS_OWNER_UAT_PENDING")
        } finally {
            scene.release();eglMakeCurrent(display,EGL_NO_SURFACE,EGL_NO_SURFACE,EGL_NO_CONTEXT)
            eglDestroySurface(display,surface);eglDestroyContext(display,context);eglTerminate(display)
        }
    }
}
