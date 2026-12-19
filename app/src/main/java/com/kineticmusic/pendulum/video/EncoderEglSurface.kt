package com.kineticmusic.pendulum.video

import android.opengl.EGL14.*
import android.opengl.EGLExt
import android.view.Surface

/** All methods, including close, run on the codec worker owning this context. */
internal class EncoderEglSurface : AutoCloseable {
    private var display = EGL_NO_DISPLAY
    private var context = EGL_NO_CONTEXT
    private var window = EGL_NO_SURFACE
    fun create(surface: Surface) {
        display = eglGetDisplay(EGL_DEFAULT_DISPLAY)
        check(display != EGL_NO_DISPLAY)
        check(eglInitialize(display, IntArray(2), 0, IntArray(2), 0))
        val configs = arrayOfNulls<android.opengl.EGLConfig>(1)
        val count = IntArray(1)
        val attrs = intArrayOf(EGL_RED_SIZE,8,EGL_GREEN_SIZE,8,EGL_BLUE_SIZE,8,
            EGL_ALPHA_SIZE,8,EGL_RENDERABLE_TYPE,EGL_OPENGL_ES2_BIT,
            EGL_SURFACE_TYPE,EGL_WINDOW_BIT,0x3142,1,EGL_NONE) // EGL_RECORDABLE_ANDROID
        check(eglChooseConfig(display,attrs,0,configs,0,1,count,0) && count[0] > 0)
        context = eglCreateContext(display,configs[0],EGL_NO_CONTEXT,intArrayOf(EGL_CONTEXT_CLIENT_VERSION,2,EGL_NONE),0)
        check(context != EGL_NO_CONTEXT)
        window = eglCreateWindowSurface(display,configs[0],surface,intArrayOf(EGL_NONE),0)
        check(window != EGL_NO_SURFACE)
        check(eglMakeCurrent(display,window,window,context))
    }
    fun swap(nanos: Long) {
        check(EGLExt.eglPresentationTimeANDROID(display,window,nanos))
        check(eglSwapBuffers(display,window))
    }
    override fun close() {
        if(display != EGL_NO_DISPLAY) {
            eglMakeCurrent(display,EGL_NO_SURFACE,EGL_NO_SURFACE,EGL_NO_CONTEXT)
            if(window != EGL_NO_SURFACE) eglDestroySurface(display,window)
            if(context != EGL_NO_CONTEXT) eglDestroyContext(display,context)
            eglReleaseThread(); eglTerminate(display)
        }
        window=EGL_NO_SURFACE; context=EGL_NO_CONTEXT; display=EGL_NO_DISPLAY
    }
}
