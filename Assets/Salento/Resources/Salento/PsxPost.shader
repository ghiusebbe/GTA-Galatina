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
            float _Levels;    // livelli per canale (63 = 16 bit della PS2, 127 = appena visibile)
            float _Sbornia;   // quanto ha bevuto chi gioca, da 0 a 1 (Core/Sbornia.cs)
            // correzione colore impostata da SalentoAtmosphere: x contrasto, y saturazione, z spalla alte luci, w vignetta
            float4 _SalentoGrade;
            float4 _SalentoTint;
            float4 _SalentoLift;

            static const float bayer[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };

            fixed4 frag (v2f_img i) : SV_Target
            {
                float3 c;
                if (_Sbornia > 0.001)
                {
                    // il mondo ondeggia come visto dall'acqua e si sdoppia; ai bordi si stringe un poco, se no entrerebbe il fuori
                    float t = _Time.y;
                    float2 uv = (i.uv - 0.5) * (1 - 0.035 * _Sbornia) + 0.5;
                    uv += float2(sin(uv.y * 6.0 + t * 1.3), cos(uv.x * 5.0 + t * 1.1)) * 0.005 * _Sbornia;
                    float2 doppio = float2(cos(t * 0.45), 0.35 * sin(t * 0.61)) * 0.011 * _Sbornia;
                    float3 a = tex2D(_MainTex, uv + doppio).rgb, b = tex2D(_MainTex, uv - doppio).rgb;
                    c = lerp(a, b, 0.42);
                }
                else c = tex2D(_MainTex, i.uv).rgb;
                if (_SalentoGrade.x > 0)
                {
                    c = c * _SalentoTint.rgb + _SalentoLift.rgb * (1 - c);
                    float l = dot(c, float3(0.299, 0.587, 0.114));
                    c = lerp(l.xxx, c, _SalentoGrade.y);
                    c = (c - 0.5) * _SalentoGrade.x + 0.5;
                    float3 alto = saturate((c - 0.7) / 0.3);                 // sopra 0.7 la luce si arrotonda invece di bruciare
                    c -= alto * alto * _SalentoGrade.z * 0.3;
                    float2 v = i.uv - 0.5;
                    c *= 1 - dot(v, v) * _SalentoGrade.w * 1.6;
                    c = saturate(c);
                }
                uint2 p = (uint2)(i.uv * _LowRes.xy);
                float d = (bayer[(p.y % 4) * 4 + (p.x % 4)] / 16.0 - 0.5) / _Levels;
                c = floor(saturate(c + d) * _Levels + 0.5) / _Levels;
                return fixed4(c, 1);
            }
            ENDCG
        }
    }
}
