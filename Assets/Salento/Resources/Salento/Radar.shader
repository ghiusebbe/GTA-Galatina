// La mappa dentro il tamburello del radar (Missions/SalentoMinimap.cs): ogni immagine si disegna su tutto il quadrato del cerchio, e qui si
// calcola quale punto della mappa cade su ogni pixel, girato con la visuale. Fuori dal cerchio e fuori dall'immagine non si vede niente.
Shader "Salento/Radar"
{
    Properties { _MainTex ("Mappa", 2D) = "white" {} }
    SubShader
    {
        Tags { "Queue" = "Overlay" "IgnoreProjector" = "True" "RenderType" = "Transparent" }
        Pass
        {
            Cull Off ZWrite Off ZTest Always
            Blend SrcAlpha OneMinusSrcAlpha

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            sampler2D _MainTex;
            float4 _Cerchio;     // raggio (x) e lato del quadrato in cui si disegna (y), in pixel dello schermo
            float4 _Mappa;       // il punto dell'immagine al centro (x, y), quanta immagine c'è in un pixel dello schermo (z), quanto è un suo pixel (w)
            float4 _Giro;        // coseno e seno della direzione della visuale

            struct Dati { float4 posto : POSITION; float2 uv : TEXCOORD0; };
            struct Passa { float4 posto : SV_POSITION; float2 p : TEXCOORD0; };

            Passa vert(Dati i)
            {
                Passa o;
                o.posto = UnityObjectToClipPos(i.posto);
                o.p = float2(i.uv.x - 0.5, 0.5 - i.uv.y) * _Cerchio.y;       // dal centro, con la y in giù
                return o;
            }

            fixed4 frag(Passa i) : SV_Target
            {
                float2 d = i.p;
                float lontano = length(d), r = _Cerchio.x;
                float2 uv = _Mappa.xy + float2(d.x * _Giro.x - d.y * _Giro.y, -d.x * _Giro.y - d.y * _Giro.x) * _Mappa.z;
                fixed4 c = tex2D(_MainTex, uv);

                float2 fuori = max(-uv, uv - 1);
                c.a *= step(max(fuori.x, fuori.y), _Mappa.w) * saturate(r - lontano + 0.5);    // un pixel in più, o fra due riquadri resta una riga
                c.rgb *= 1 - 0.42 * pow(saturate((lontano / r - 0.8) / 0.2), 1.5);    // l'ombra del legno sulla pelle
                return c;
            }
            ENDCG
        }
    }
}
