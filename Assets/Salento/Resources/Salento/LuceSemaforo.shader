// Luce accesa di un semaforo: disco brillante con un po' di alone, additivo, sempre girato verso la telecamera.
// Si vede solo da davanti (la normale è il verso in cui guarda la lente). Le mesh le fa Semafori.cs.
Shader "Salento/LuceSemaforo"
{
    Properties { _Size ("Raggio (m)", Float) = 0.26 }
    SubShader
    {
        Tags { "Queue" = "Transparent+11" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Blend One One
        ZWrite Off
        Cull Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            float _Size;

            struct appdata { float4 vertex : POSITION; float3 normal : NORMAL; float4 color : COLOR; float2 uv : TEXCOORD0; };
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 col : TEXCOORD1; };

            v2f vert (appdata v)
            {
                v2f o;
                float3 w = mul(unity_ObjectToWorld, v.vertex).xyz;
                float davanti = dot(normalize(_WorldSpaceCameraPos - w), normalize(v.normal));
                float4 c = mul(UNITY_MATRIX_V, float4(w, 1));
                float dist = -c.z;
                c.xyz *= 1 - min(0.15, dist * 0.5) / max(dist, 0.01);     // appena davanti alla lente
                c.xy += (v.uv - 0.5) * 2 * _Size * (1 + dist * 0.012);    // da lontano un po' più grande, se no sparisce
                o.pos = mul(UNITY_MATRIX_P, c);
                o.uv = v.uv;
                o.col = v.color.rgb * saturate(davanti * 4) * (1 - saturate((dist - 260) / 60));
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float r = length(i.uv - 0.5) * 2;
                float lente = 1 - smoothstep(0.34, 0.42, r);              // la lente è 10 cm su 26
                float alone = saturate(1 - r);
                return fixed4(i.col * (lente + alone * alone * 0.45), 1);
            }
            ENDCG
        }
    }
}
