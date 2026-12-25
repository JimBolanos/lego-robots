//RCX2DEF.h - 
//////////////////////////////////////////
//Last edit: September 19, 2000
//
// History:
//
// 11-09-2000	rlb		created, added rcx_ClearTimers
// 19-09-2000	rlb		created, added rcx_Multiply and rcx_Divide
//////////////////////////////////////////

sensor tSensor1 on 1
tSensor1 is unknown as raw
sensor tSensor2 on 2
tSensor2 is unknown as raw
sensor tSensor3 on 3
tSensor3 is unknown as raw


timer timer1
timer timer2
timer timer3

var counter1 = 0

macro rcx_ClearTimers {
clear timer1
clear timer2
clear timer3
}

macro rcx_Multiply( lhs, rhs ) {
	local inLhs = lhs
	local inRhs = rhs
	lhs = ((inLhs / 10) * inRhs) + ((inLhs - (10 * (inLhs/10))) * inRhs / 10)
}
macro rcx_Divide( lhs, rhs ) {
	local inLhs = lhs
	local inRhs = rhs
	lhs = (inLhs / inRhs) * 10 + ((inLhs - (inLhs / inRhs) * inRhs) * 10) / inRhs
}


macro rcx_Priority( p ) {

	priority p

}

macro rcx_ClearIRMessage {

	clear message
}



macro rcx_Calibrate(nSensorType,nPorts) {
}





Macro bb_TuneRibbet(num) {
tone 33 for 50 
wait 80 
tone 33 for 50 
wait 50
}

Macro bb_TuneWhat(num) {
tone 2358 for 50 
wait 80 
tone 2101 for 50 
wait 80 
tone 2358 for 50 
wait 50
}


Macro bb_TuneCelebration(num) {
tone 521 for 20 
wait 30 
tone 521 for 10 
wait 15 
tone 521 for 10 
wait 30 
tone 579 for 50 
wait 70 
tone 651 for 20 
wait 30 
tone 579 for 20 
wait 30 
tone 651 for 20 
wait 30 
tone 781 for 70 
wait 70
}


Macro bb_TuneThatsAll(num) {
tone 220 for 50 
wait 70 
tone 440 for 50 
wait 70 
tone 391 for 40 
wait 60 
tone 347 for 20 
tone 329 for 10 
wait 40 
tone 295 for 30 
wait 40
tone 263 for 70
wait 70}

Macro bb_TuneHereWeGo(num) {
tone 223 for 10 
wait 15 
tone 240 for 10 
wait 15 
 tone 260 for 10 
wait 15 
tone 284 for 10 
wait 10}

Macro bb_TuneChirp(num) {
tone 5000 for 1 
wait 8 
tone 4032 for 1 
wait 8
tone 4545 for 1 
wait 3 
tone 4545 for 2 
wait 3
tone 4545 for 1 
wait 1}



Macro bb_TuneTweetiePie(num) {
repeat 2 {repeat 4 {tone 5000 for 1 wait 5 tone 4386 for 1 wait 8} 
					   repeat 5 {tone 4808 for 1 wait 2}
					   wait 5}
}

Macro bb_TuneAlienChirp(num) {
tone 2232 for 10 
tone 1736 for 10 
tone 1202 for 10 
wait 30}

Macro bb_TuneFifth(num) {
	repeat 3 {
		tone 659 for 15 
		wait 20
	} 
	tone 494 for 30 
	wait 60
	repeat 3 {
		tone 494 for 15 
		wait 20
	} 
	tone 330 for 30 
	wait 60
}

Macro bb_TuneMumble(num) {
	repeat random 5 to 15 
	{
		tone random 40 to 100 for 1 
			wait 1
	}
}

Macro bb_TuneTwitter(num) {
	repeat 20 
	{
		tone random 2000 to 4000 for 1 
		wait 1
	}
}



Macro bb_FurElise(num) {
tone 622 for 40
wait 40
tone 587 for 40
wait 40
tone 622 for 40
wait 40
tone 587 for 40
wait 40
tone 622 for 40
wait 40
tone 466 for 40
wait 40
tone 554 for 40
wait 40
tone 494 for 40
wait 40
tone 415 for 40
wait 80
}


Macro bb_Stroll(num) {
	
	repeat 2 {
		bb_PlayNote( 392, 20, 20 )
		wait 10
		bb_PlayNote( 466, 20, 20 )
		bb_PlayNote( 392, 10, 10 )
		bb_PlayNote( 415, 40, 40 )
		wait 10
		bb_PlayNote( 523, 20, 20 )
		bb_PlayNote( 466, 20, 20 )
		bb_PlayNote( 415, 20, 20 )
		bb_PlayNote( 698, 20, 20 )
		wait 10
		bb_PlayNote( 831, 20, 20 )
		wait 10
		bb_PlayNote( 622, 40, 40 )
		wait 10
		bb_PlayNote( 622, 10, 10 )
		bb_PlayNote( 554, 10, 10 )
		bb_PlayNote( 523, 20, 20 )
		bb_PlayNote( 466, 20, 20 )
	}
	bb_PlayNote( 415, 20, 20 )

}

macro bb_Spookey(num) {

	repeat 3 {

		tone 2000 for 10
		wait 10
		tone 2100 for 10
		wait 10
		tone 2200 for 10
		wait 10
		tone 2300 for 10
		wait 10
		tone 2400 for 10
		wait 10
		tone 2500 for 10
		wait 10
		tone 2600 for 10
		wait 10
		tone 2700 for 10
		wait 10
		tone 2800 for 10
		wait 10
		tone 2900 for 10
		wait 10
		tone 3000 for 10
		wait 10

		tone 3000 for 10
		wait 10
		tone 2900 for 10
		wait 10
		tone 2800 for 10
		wait 10
		tone 2700 for 10
		wait 10
		tone 2600 for 10
		wait 10
		tone 2500 for 10
		wait 10
		tone 2400 for 10
		wait 10
		tone 2300 for 10
		wait 10
		tone 2200 for 10
		wait 10
		tone 2100 for 10
		wait 10
		tone 2000 for 10
	}


}

Macro bb_RiseAndShine(num) {
	
		repeat 1 {
			bb_PlayNote( 622, 40, 40 )
			bb_PlayNote( 784, 20, 20 )
			bb_PlayNote( 932, 20, 20 )
			bb_PlayNote( 831, 20, 20 )
			bb_PlayNote( 1047, 20, 20 )
			bb_PlayNote( 1245, 20, 20 )
			bb_PlayNote( 1109, 40, 40 )
			bb_PlayNote( 1397, 20, 20 )
			bb_PlayNote( 1661, 20, 20 )
			bb_PlayNote( 831, 20, 20 )
			bb_PlayNote( 1047, 20, 20 )
			bb_PlayNote( 1245, 20, 20 )
			bb_PlayNote( 831, 20, 20 )
			bb_PlayNote( 1047, 20, 20 )
		}
		bb_PlayNote( 622, 40, 40 )

}

Macro bb_NoonBeam(num) {
	
		repeat 1 {
			bb_PlayNote( 831, 10, 10 )
			bb_PlayNote( 740, 10, 10 )
			bb_PlayNote( 698, 10, 10 )
			bb_PlayNote( 622, 10, 10 )
			bb_PlayNote( 415, 10, 10 )
			bb_PlayNote( 415, 20, 20 )
			bb_PlayNote( 622, 20, 20 )
			bb_PlayNote( 740, 20, 20 )
			bb_PlayNote( 622, 20, 20 )
			bb_PlayNote( 698, 20, 20 )
			bb_PlayNote( 831, 20, 20 )
			bb_PlayNote( 698, 10, 10 )
			bb_PlayNote( 622, 10, 10 )
			bb_PlayNote( 698, 10, 10 )
			bb_PlayNote( 740, 20, 20 )
			bb_PlayNote( 932, 20, 20 )
			bb_PlayNote( 740, 20, 20 )
			bb_PlayNote( 831, 20, 20 )
			wait 50
			bb_PlayNote( 831, 10, 10 )
		}
		bb_PlayNote( 831, 10, 10 )
		bb_PlayNote( 740, 10, 10 )
		bb_PlayNote( 698, 10, 10 )
		bb_PlayNote( 622, 10, 10 )
		bb_PlayNote( 415, 40, 40 )

}

Macro bb_Lullabye(num) {
	
		repeat 1 {
			bb_PlayNote( 2093, 20, 20 )
			wait 10
			bb_PlayNote( 1661, 20, 20 )
			wait 10
			bb_PlayNote( 1245, 20, 20 )
			wait 10
			bb_PlayNote( 1109, 20, 20 )
			wait 10
			bb_PlayNote( 1047, 20, 20 )
			wait 10
			bb_PlayNote( 932, 20, 20 )
			wait 10
			bb_PlayNote( 831, 20, 20 )
			wait 10
			bb_PlayNote( 932, 20, 20 )
			wait 10
			bb_PlayNote( 1047, 20, 20 )
			wait 10
			bb_PlayNote( 1109, 20, 20 )
			wait 10
			bb_PlayNote( 1245, 20, 20 )
			wait 10
			bb_PlayNote( 1661, 20, 20 )
			wait 10
			bb_PlayNote( 2093, 20, 20 )
			wait 10
			bb_PlayNote( 1661, 20, 20 )
			wait 10
			bb_PlayNote( 1245, 20, 20 )
			wait 10
			bb_PlayNote( 1109, 20, 20 )
			wait 10
			bb_PlayNote( 1047, 20, 20 )
			wait 10
			bb_PlayNote( 1109, 20, 20 )
			wait 10
			bb_PlayNote( 1245, 20, 20 )
			wait 10
			bb_PlayNote( 1661, 20, 20 )
			wait 10
			bb_PlayNote( 2093, 20, 20 )
			wait 10
			bb_PlayNote( 1661, 40, 40 )
			wait 40
		}

}

Macro bb_Computer(num) {
	
		repeat 300 {
			tone ( Random 1000 to 16000 ) for 10
		}

}


macro bb_Init {

bb_Forward(A, C, 100)
bb_TurnLeft(A, C, 100)
bb_TurnRight(A, C, 100)
bb_Backward(A, C, 100)
bb_SpinLeft(A, C, 100)
bb_SpinRight(A, C, 100)
bb_ZigZag(A, C, 1, 25 )
bb_Shake(A, C, 1, 25 )
bb_Dance(A, C, 1, 25 )
bb_RandomMove(A, C, 1 )
bb_PointToLight(A, C, 0, 100, 20)
bb_PointToDark(A, C, 0 , 100, 20)
bb_RotateLeft(C, 100)
bb_RotateRight(C, 100)
bb_MoveArm(A, 100)
bb_OpenDoor(A, 100)
bb_CloseDoor(A, 100)
bb_TrayOut(C, 100)
bb_TrayIn(C, 100)
bb_RaiseGlasses(C, 100)
bb_LowerGlasses(C, 100)
bb_GoForward(C, 100)
bb_BackTurn(C, 100)
bb_Load(A, 100)
bb_Unload(A, 100)
bb_Dispense(A, 100)
bb_DropOff(A, 100)
bb_RaiseArm(C, 100)
bb_LowerArm(C, 100)
bb_PlayNote( 330, 20, 20 )
bb_MotorControl ( [A B C  ] , [  ] , [ A B C  ] , 100 )
bb_Stop( [ A B C  ] )
bb_Float( [ A B C  ] )


bb_TuneRibbet(2)
bb_TuneWhat(3)
bb_TuneCelebration(4)
bb_TuneThatsAll(5)
bb_TuneHereWeGo(6)
bb_TuneChirp(7)
bb_TuneTweetiePie(8)
bb_TuneAlienChirp(9)
bb_TuneFifth(10)
bb_TuneMumble(11)
bb_TuneTwitter(12)
bb_RiseAndShine(13)
bb_FurElise(14)
bb_Stroll(15)
bb_Spookey(16)
bb_NoonBeam(17)
bb_Lullabye(18)
bb_Lullabye(19)
bb_Computer(20)


}


macro rcx_VarDelay {
	wait 10
}


macro rcx_ProgramBegin {

}