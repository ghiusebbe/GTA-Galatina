// La mappa grande (Missions/CartaDisegno.cs): fogli piatti di un colore solo, disegnati in una RenderTexture.
// Le strisce (strade, contorni) si allargano qui: così restano larghe almeno qualche pixel anche da lontano.
Shader "Salento/Carta"
{
    SubShader
    {
        Tags { "Queue" = "Overlay" "IgnoreProjector" = "True" }
        Pass
        {
            Cull Off ZWrite Off ZTest Always
            Blend SrcAlpha OneMinusSrcAlpha
            ColorMask RGB

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            float4 _CartaVista;     // centro (x, y) e scala fino ai bordi dello schermo (z, w)
            float4 _CartaRiga;      // mezza larghezza minima (x) e bordo in più (y), in metri
            float4 _CartaColore;

            struct Dati
            {
                float4 posto : POSITION;     // x = est, y = nord
                float3 verso : TEXCOORD0;    // da che parte si allarga (x, y) e di quanti metri (z)
            };

            float4 vert(Dati i) : SV_POSITION
            {
                float2 p = i.posto.xy + i.verso.xy * (max(i.verso.z, _CartaRiga.x) + _CartaRiga.y);
                p = (p - _CartaVista.xy) * _CartaVista.zw;
                #if UNITY_UV_STARTS_AT_TOP
                p.y = -p.y;                  // si disegna sempre in una RenderTexture: con Direct3D ha la prima riga in alto
                #endif
                return float4(p, 0.5, 1);
            }

            fixed4 frag() : SV_Target { return _CartaColore; }
            ENDCG
        }
    }
}
