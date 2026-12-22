// Schiuma lungo la riva: una striscia a pelo d'acqua (World/Riva.cs). uv.y = 0 contro la terra, 1 dove finisce;
// uv.x = metri lungo la costa. L'onda arriva, si rompe e si ritira, sfasata da un punto all'altro.
Shader "Salento/Schiuma"
{
    Properties
    {
        _Grana ("Bollicine (R grandi, G fini, B filamenti)", 2D) = "gray" {}
    }
    SubShader
    {
        Tags { "Queue" = "Transparent+1" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        LOD 100

        Pass
        {
            Tags { "LightMode" = "ForwardBase" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "UnityCG.cginc"
            #include "Lighting.cginc"

            sampler2D _Grana;

            struct v2f
            {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 wpos : TEXCOORD1;
                UNITY_FOG_COORDS(2)
            };

            v2f vert (appdata_base v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = v.texcoord.xy;
                o.wpos = mul(unity_ObjectToWorld, v.vertex).xyz;
                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            // corpo a parte: lo prova anche il visore fuori da Unity
            fixed quanta (float2 uv, float2 p, float t)
            {
                fixed3 a = tex2D(_Grana, p * 0.061 + t * float2(0.010, -0.007)).rgb;
                fixed3 b = tex2D(_Grana, p * 0.19 - t * float2(0.013, 0.009)).rgb;
                float fase = t * 0.55 + a.r * 4.0 + sin(uv.x * 0.11) * 1.7;      // ogni pezzo di riva ha la sua onda
                float fronte = 0.40 + 0.26 * sin(fase);                         // fin dove è arrivata
                float riva = 1 - smoothstep(0.0, 0.34, uv.y);                   // sempre un filo contro la terra
                float cresta = 1 - smoothstep(0.0, 0.13, abs(uv.y - fronte));
                float scia = saturate(1 - uv.y / fronte) * step(uv.y, fronte);
                float s = riva * 0.75 + cresta * 0.85 + scia * 0.40;
                s = saturate((s + (a.g + b.r) * 0.75 - 1.02) * 2.4) * (0.55 + 0.45 * b.b);
                return s * (1 - smoothstep(0.72, 1.0, uv.y));
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float lontano = saturate(length(_WorldSpaceCameraPos - i.wpos) / 260);
                float s = quanta(i.uv, i.wpos.xz, _Time.y) * (1 - 0.65 * lontano);
                float3 luce = saturate(UNITY_LIGHTMODEL_AMBIENT.rgb * 0.9 + _LightColor0.rgb * 0.75 * saturate(_WorldSpaceLightPos0.y + 0.25));
                fixed4 o = fixed4(float3(0.93, 0.97, 0.98) * luce, s * 0.86);
                UNITY_APPLY_FOG(i.fogCoord, o);
                return o;
            }
            ENDCG
        }
    }
    FallBack Off
}
