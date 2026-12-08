// Look PS2: colori ridotti con dithering Bayer 4x4 leggero, calcolato sui pixel dell immagine piccola.
Shader "Hidden/Salento/PsxPost"
{
    Properties { _MainTex ("", 2D) = "white" {} }
    SubShader
    {
        ZTest Always Cull Off ZWrite Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment frag
            #include "UnityCG.cginc"

            sampler2D _MainTex;
            float4 _LowRes;   // larghezza, altezza dell'immagine piccola
            float _Levels;    // livelli per canale (63 = 16 bit con dithering)

            static const float bayer[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };

            fixed4 frag (v2f_img i) : SV_Target
            {
                float3 c = tex2D(_MainTex, i.uv).rgb;
                uint2 p = (uint2)(i.uv * _LowRes.xy);
                float d = (bayer[(p.y % 4) * 4 + (p.x % 4)] / 16.0 - 0.5) / _Levels;
                c = floor(saturate(c + d) * _Levels + 0.5) / _Levels;
                return fixed4(c, 1);
            }
            ENDCG
        }
    }
}
