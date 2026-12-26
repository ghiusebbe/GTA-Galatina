// Neon sotto la scocca (Core/ModificheAuto.cs, officina): i tubi e il chiarore a terra, in una mesh sola e senza luci vere.
// I vertici li scrive Tools/modifiche_veicoli.py ("neon"): rosso = forza, verde = 1 sui tubi e 0 sul chiarore.
Shader "Salento/NeonAuto"
{
    Properties
    {
        _Color ("Colore", Color) = (0.1, 0.45, 1, 1)
    }
    SubShader
    {
        Tags { "Queue" = "Transparent+5" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Blend One One
        ZWrite Off
        Cull Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "UnityCG.cginc"

            fixed4 _Color;
            float _SalentoLampade;   // 0 giorno .. 1 notte (da Lampioni.cs)

            struct appdata { float4 vertex : POSITION; fixed4 color : COLOR; };
            struct v2f
            {
                float4 pos : SV_POSITION;
                half2 dati : TEXCOORD0;      // x = forza, y = tubo
                UNITY_FOG_COORDS(1)
            };

            v2f vert (appdata v)
            {
                v2f o;
                float3 c = UnityObjectToViewPos(v.vertex);
                // il chiarore sta a un dito da terra: si avvicina alla telecamera lungo il suo sguardo (a schermo non si sposta),
                // così non sparisce sotto l'asfalto quando la sospensione si schiaccia o la strada non è piana
                float d = length(c);
                c *= 1 - (1 - v.color.g) * min(0.22, d * 0.1) / max(d, 0.01);
                o.pos = mul(UNITY_MATRIX_P, float4(c, 1));
                o.dati = v.color.rg;
                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                half buio = lerp(0.40, 1.0, saturate(_SalentoLampade));          // col sole si vede appena
                half terra = i.dati.x * i.dati.x * 0.85 * buio;
                half3 col = lerp(_Color.rgb * terra, _Color.rgb * 0.9 + 0.35, i.dati.y);      // il tubo acceso tira al bianco
                UNITY_APPLY_FOG_COLOR(i.fogCoord, col, fixed4(0, 0, 0, 0));
                return fixed4(col, 1);
            }
            ENDCG
        }
    }
}
