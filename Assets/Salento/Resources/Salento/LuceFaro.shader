// Luce di un faro (LuceFaro.cs): i fasci e il bagliore della lanterna, tutto additivo e sempre girato verso la telecamera.
// L'oggetto gira attorno alla verticale e i fasci con lui.
// Vertici: x = 0 fascio (y = lato, z = quanto lontano, uv = direzione), x = 1 bagliore (y, z = angoli del quadrato).
// Il bagliore cresce col lampo, quando un fascio passa sulla telecamera: è quello che si vede da lontano.
Shader "Salento/LuceFaro"
{
    Properties
    {
        _Color ("Colore", Color) = (1, 0.95, 0.82, 1)
        _Lungo ("Lunghezza del fascio (m)", Float) = 170
        _Apre ("Quanto si allarga (m ogni metro)", Float) = 0.045
        _Forza ("Forza del fascio", Float) = 0.5
        _Lampo ("Lampo 0..1 (da LuceFaro.cs)", Float) = 0
        _Acceso ("Acceso 0..1 (da LuceFaro.cs)", Float) = 1
    }
    SubShader
    {
        Tags { "Queue" = "Transparent+11" "RenderType" = "Transparent" "IgnoreProjector" = "True" "DisableBatching" = "True" }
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
            float _Lungo, _Apre, _Forza, _Lampo, _Acceso;
            float _SalentoLampade;   // 0 giorno .. 1 notte (da Lampioni.cs)

            struct appdata { float4 vertex : POSITION; float2 uv : TEXCOORD0; };
            struct v2f
            {
                float4 pos : SV_POSITION;
                float3 uv : TEXCOORD0;      // fascio: x = lato * mezza larghezza, y = mezza larghezza, z = quanto lontano; bagliore: x, y = angolo
                float2 dati : TEXCOORD1;    // x = 1 bagliore, y = forza
            };

            v2f vert (appdata v)
            {
                v2f o;
                float3 centro = mul(unity_ObjectToWorld, float4(0, 0, 0, 1)).xyz;
                float lontano = _ProjectionParams.z;                       // oltre non si disegna niente (fine della nebbia)
                if (v.vertex.x < 0.5)
                {
                    float s = v.vertex.z;
                    float3 asse = normalize(mul((float3x3)unity_ObjectToWorld, float3(v.uv.x, 0, v.uv.y)));
                    float3 p = centro + asse * (0.5 + s * _Lungo);
                    float3 vista = _WorldSpaceCameraPos - p;
                    float d = length(vista);
                    float3 lato = cross(asse, vista / d);
                    float taglio = length(lato);                           // 0 quando si guarda lungo il fascio: lì resta il bagliore
                    float largo = 0.42 + s * _Lungo * _Apre;
                    o.pos = mul(UNITY_MATRIX_VP, float4(p + lato / max(taglio, 0.001) * v.vertex.y * largo, 1));
                    o.uv = float3(v.vertex.y * largo, largo, s);
                    o.dati = float2(0, saturate(taglio * 4) * saturate(d / 12) * (1 - smoothstep(lontano * 0.4, lontano * 0.85, d)));
                }
                else
                {
                    float3 c = mul(UNITY_MATRIX_V, float4(centro, 1)).xyz;
                    float d = length(c);
                    float largo = (1.3 + d * 0.011) * (1 + _Lampo * 1.6);
                    // un po' verso la telecamera, fuori dal vetro e dai montanti; e mai oltre la fine del disegno,
                    // rimpicciolendo quanto si avvicina: a schermo resta uguale
                    float k = min(1 - min(2.2, d * 0.5) / max(d, 0.01), lontano * 0.95 / max(d, 0.01));
                    c = c * k;
                    c.xy += v.vertex.yz * largo * k;
                    o.pos = mul(UNITY_MATRIX_P, float4(c, 1));
                    o.uv = float3(v.vertex.yz, 0);
                    o.dati = float2(1, saturate((d - 2) / 4) * (1 - smoothstep(2500, 4000, d)));
                }
                o.dati.y *= _SalentoLampade * _Acceso;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float3 col;
                if (i.dati.x < 0.5)
                {
                    float r = saturate(1 - abs(i.uv.x / max(i.uv.y, 0.001)));
                    float s = i.uv.z;
                    col = _Color.rgb * (r * r * (3 - 2 * r) * (1 - s) * (1 - s) * _Forza);
                }
                else
                {
                    float alone = saturate(1 - length(i.uv.xy));
                    float a = alone * alone * (0.22 + 0.6 * _Lampo) + pow(alone, 8) * (0.9 + 1.4 * _Lampo);
                    col = lerp(_Color.rgb, float3(1, 1, 0.97), pow(alone, 5)) * a;
                }
                return fixed4(col * i.dati.y, 1);
            }
            ENDCG
        }
    }
}
