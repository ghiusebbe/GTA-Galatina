// Corona dei lampioni come in GTA San Andreas: un alone additivo sempre girato verso la telecamera,
// un po' più grande da lontano così i lampioni si vedono accesi fino in fondo alla via.
// Ogni lampione è un quadrato coi 4 vertici nel centro della lanterna: li apre il vertex shader.
Shader "Salento/LampCorona"
{
    Properties { _Color ("Colore", Color) = (1.4, 0.95, 0.5, 1) _Size ("Raggio (m)", Float) = 1.0 }
    SubShader
    {
        Tags { "Queue" = "Transparent+10" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Blend One One
        ZWrite Off
        Cull Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            float4 _Color;
            float _Size;
            float _SalentoLampade;   // 0 giorno .. 1 notte (da Lampioni.cs)

            struct appdata { float4 vertex : POSITION; float2 uv : TEXCOORD0; };
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float fade : TEXCOORD1; };

            v2f vert (appdata v)
            {
                v2f o;
                float4 c = mul(UNITY_MATRIX_V, float4(mul(unity_ObjectToWorld, v.vertex).xyz, 1));
                float dist = -c.z;
                float s = _Size * (1 + dist * 0.012);
                // un filo verso la telecamera: non si taglia dentro il vetro. Lungo la linea di vista (tutte e tre le
                // coordinate): spostando solo z l'alone scivolava via dalla lanterna verso il bordo dello schermo
                c.xyz *= 1 - min(0.6, dist * 0.5) / max(dist, 0.01);
                c.xy += (v.uv - 0.5) * 2 * s;
                o.pos = mul(UNITY_MATRIX_P, c);
                o.uv = v.uv;
                o.fade = saturate((dist - 1.5) / 2) * (1 - saturate((dist - 260) / 80)) * _SalentoLampade;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float r = length(i.uv - 0.5) * 2;
                float alone = saturate(1 - r);
                float a = alone * alone * 0.55 + pow(alone, 8) * 1.2;   // alone morbido + nocciolo bianco caldo
                float3 col = lerp(_Color.rgb, float3(1, 0.97, 0.9), pow(alone, 6));
                return fixed4(col * a * i.fade, 1);
            }
            ENDCG
        }
    }
}
