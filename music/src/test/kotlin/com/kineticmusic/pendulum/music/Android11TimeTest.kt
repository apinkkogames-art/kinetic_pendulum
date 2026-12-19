package com.kineticmusic.pendulum.music

import java.math.BigInteger
import org.junit.Assert.*
import org.junit.Test

class Android11TimeTest {
    @Test fun exactLongRangeAndSignMatchJdk() {
        for(n in listOf(Long.MIN_VALUE,-1L,0L,1L,Long.MAX_VALUE)) {
            val big=BigInteger.valueOf(n)
            assertEquals(big.longValueExact(),big.longExactCompat())
        }
        for(big in listOf(BigInteger.valueOf(Long.MAX_VALUE)+BigInteger.ONE,
            BigInteger.valueOf(Long.MIN_VALUE)-BigInteger.ONE,BigInteger.ONE.shiftLeft(256))) {
            assertThrows(ArithmeticException::class.java) {big.longExactCompat()}
        }
    }
    @Test fun catalogTimingStillUsesExactNanosecondAndSampleBoundaries() {
        for(song in SongCatalog.entries) {
            val time=ScoreTime(song.score.totalTicks.toLong(),0,0,song.defaults.bpm)
            val numerator=BigInteger.valueOf(song.score.totalTicks.toLong())*BigInteger.valueOf(60)
            val denominator=BigInteger.valueOf(song.defaults.bpm.toLong()*SongArrangement.PPQ)
            for(rate in listOf(44_100,48_000,1_000_000_000)) {
                val qr=(numerator*BigInteger.valueOf(rate.toLong())).divideAndRemainder(denominator)
                val expected=(qr[0]+if(qr[1]>BigInteger.ZERO)BigInteger.ONE else BigInteger.ZERO).longValueExact()
                assertEquals(expected,if(rate==1_000_000_000)time.nanos() else time.frame(rate))
            }
        }
    }
}
