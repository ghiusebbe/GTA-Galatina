// Acqua del mare e delle fontane, leggera (va anche sui telefoni): niente riflessi veri né mappa di profondità.
// Increspature = una texture di onde (SalentoMaterials.Onde) letta a tre scale che scorrono in versi diversi;
// guardando in giù l'acqua è turchese e trasparente (si vede il fondale), verso l'orizzonte blu e piena col
// colore del cielo; il sole ci luccica sopra. Di notte segue la luce dell'ambiente.
Shader "Salento/Mare"
{
    Properties
    {
        _Color ("Acqua bassa (alpha = trasparenza guardando in giù)", Color) = (0.04, 0.40, 0.52, 0.84)
        _Fondo ("Acqua profonda", Color) = (0.02, 0.15, 0.30, 1)
        _Onde ("Onde (RG = pendenza)", 2D) = "gray" {}
        _Forza ("Forza delle increspature", Float) = 0.55
        _Passo ("Fittezza e velocità delle onde (1, 1 = mare; di più nelle vasche)", Vector) = (1, 1, 0, 0)
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        LOD 100

        Pass
        {
            Tags { "LightMode" = "ForwardBase" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "UnityCG.cginc"
            #include "Lighting.cginc"

            fixed4 _Color, _Fondo;
            sampler2D _Onde;
            float _Forza;
            float4 _Passo;

            struct v2f
            {
                float4 pos : SV_POSITION;
                float3 wpos : TEXCOORD0;
                UNITY_FOG_COORDS(1)
            };

            v2f vert (appdata_base v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.wpos = mul(unity_ObjectToWorld, v.vertex).xyz;
                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float2 p = i.wpos.xz * _Passo.x;
                float t = _Time.y * _Passo.y;
                float3 versoCamera = _WorldSpaceCameraPos - i.wpos;
                float vicino = saturate(1 - length(versoCamera) / 220);

                // onde lunghe, medie e (solo da vicino) increspature fitte
                float2 a = tex2D(_Onde, p * 0.0087 - t * float2(0.006, 0.009)).rg;
                float2 b = tex2D(_Onde, p * 0.031 + t * float2(0.011, 0.007)).rg;
                float2 c = tex2D(_Onde, p * 0.11 + t * float2(-0.020, 0.016)).rg;
                float2 pend = (a + b - 1) + (c - 0.5) * vicino;
                float3 N = normalize(float3(pend.x * _Forza, 1, pend.y * _Forza));

                float3 V = normalize(versoCamera);
                float3 L = normalize(_WorldSpaceLightPos0.xyz);
                float fres = pow(1 - saturate(dot(V, N)), 4);

                // luce piena = 1 (ambiente e sole insieme arrivano a 1,5 e sbiancavano l'acqua)
                float3 luce = saturate(UNITY_LIGHTMODEL_AMBIENT.rgb * 0.8 + _LightColor0.rgb * saturate(dot(N, L)) * 0.6);
                float3 col = lerp(_Color.rgb, _Fondo.rgb, saturate(fres * 1.4)) * luce;
                col += unity_FogColor.rgb * fres * 0.25;                                    // il cielo verso l'orizzonte
                col += _LightColor0.rgb * pow(saturate(dot(normalize(L + V), N)), 140) * 1.6;   // luccichio del sole
                col += luce * smoothstep(0.66, 0.78, a.r * 0.5 + b.g * 0.5) * 0.10;         // creste più chiare

                fixed4 o = fixed4(col, lerp(_Color.a, 1, saturate(fres * 1.6)));
                UNITY_APPLY_FOG(i.fogCoord, o);
                return o;
            }
            ENDCG
        }
    }
    FallBack "Transparent/Diffuse"
}
