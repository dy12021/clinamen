// A small flock crossing the sun after the densest gust.
#pragma once
#include "common.h"
void swifts(){
    if(tm<3.1f)return;
    Dice d(895321u);
    for(int j=0;j<19;j++){
        float lag=d(-1.44f,.34f),k=tm-4.79f+lag;
        float speed=d(8.84f,11.17f),z=d(-26.f,-13.8f);
        float offset=d(0,TAU),rise=d(-1.87f,2.81f);
        float span=d(.393f,.842f);
        float x=-29.7f+k*speed;
        float y=8.1f+22.98f*step(-.41f,1.41f,k)+6.04f*step(1.f,3.93f,k)+rise+.694f*sinf(k*2.2f+offset);
        V body{x,y,z+3.13f*cosf(k*1.44f+offset)};
        float cycle=offset+tm*d(12.83f,17.5f);
        V forward=unit(V{.94f,.079f*sinf(3*k+offset)+step(1.71f,-.19f,k),.68f+.41f*sinf(k*1.27f+offset)});
        V up=unit(Y+.39f*sin(2.6f*k+offset)*Z);
        V across=unit(cross(forward,up));
        float flap=.72f*sinf(cycle)*(.27f+.73f*wave(k*2.17f+offset));
        V lift=unit(up+.18f*Z);
        for(float s:{-1.f,1.f}){
            V root=body+span*.087f*across*s;
            V elbow=root+span*(across*(s*.39f)+lift*(.23f+.41f*flap)+forward*.12f);
            V bend=elbow+span*(across*(s*.26f)+lift*(.48f*flap+.014f)-forward*.084f);
            V tip=bend+span*(across*(s*.39f)+lift*(.46f*flap-.165f)-forward*.34f);
            quad(root+.136f*span*forward,elbow+.129f*span*forward,elbow-.177f*span*forward,root-.19f*span*forward,EBONY);
            quad(elbow+.129f*span*forward,bend+.113f*span*forward,bend-.09f*span*forward,elbow-.177f*span*forward,EBONY);
            tri(bend+.113f*span*forward,tip,bend-.09f*span*forward,EBONY);
        }
        beam(body+span*.295f*forward,body-span*.349f*forward,span*.128f,EBONY);
        tri(body-.221f*span*forward,body-.452f*span*forward-.118f*span*across,body-.469f*span*forward+.129f*span*across,EBONY);
    }
}
