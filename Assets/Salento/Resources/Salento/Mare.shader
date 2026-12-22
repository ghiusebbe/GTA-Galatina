// Acqua del mare e delle fontane, leggera (va anche sui telefoni): niente telecamera dei riflessi né mappa di profondità.
// Increspature = una texture di onde (SalentoMaterials.Onde) letta a tre scale che scorrono in versi diversi;
// guardando in giù l'acqua è turchese e trasparente (si vede il fondale), verso l'orizzonte riflette il cielo di
// quel momento (Cielo.cginc: sfumatura, alone del sole, nuvole). Il sole e la luna ci lasciano la scia, spezzata
// dalle onde: più sono bassi, più è lunga.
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
            #pragma target 3.0
            #include "UnityCG.cginc"
            #include "Lighting.cginc"
            #include "Cielo.cginc"

            fixed4 _Color, _Fondo;
            sampler2D _Onde;
            sampler2D _CieloNuvole;      // giro d'orizzonte delle nuvole, messo da World/Cielo.cs
            float _Forza;
            float4 _Passo;
            sampler2D _SalentoBasso;     // dov'è bassa l'acqua del mare: 1 a riva di una spiaggia, 0 al largo. Spiagge.cs
            float4 _SalentoBassoRect;    // xy = angolo in basso (x, z), zw = 1 / lato in metri (0 = la mappa non c'è)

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
                float quanto = length(versoCamera);
                float vicino = saturate(1 - quanto / 220);
                float lontano = saturate(quanto / 420);

                // onde lunghe, medie e (solo da vicino) due increspature fitte
                float2 a = tex2D(_Onde, p * 0.0087 - t * float2(0.006, 0.009)).rg;
                float2 b = tex2D(_Onde, p * 0.031 + t * float2(0.011, 0.007)).rg;
                float2 c = tex2D(_Onde, p * 0.11 + t * float2(-0.020, 0.016)).rg;
                float2 d = tex2D(_Onde, p * 0.37 + t * float2(0.041, -0.033)).rg;           // il pizzicorio sotto barca
                float2 lunghe = a + b - 1;
                float2 pend = (lunghe + (c - 0.5) * vicino + (d - 0.5) * saturate(1 - quanto / 60) * 0.55) * _Forza;
                float3 N = normalize(float3(pend.x, 1, pend.y));

                float3 V = versoCamera / quanto;
                float3 L = normalize(_WorldSpaceLightPos0.xyz);
                float fres = pow(1 - saturate(dot(V, N)), 4);

                // luce piena = 1 (ambiente e sole insieme arrivano a 1,5 e sbiancavano l'acqua)
                float3 luce = saturate(UNITY_LIGHTMODEL_AMBIENT.rgb * 0.8 + _LightColor0.rgb * saturate(dot(N, L)) * 0.6);
                // davanti alle spiagge l'acqua è bassa: prima si vede la sabbia, poi turchese, poi chiazze scure di posidonia
                float2 largo2 = tex2D(_Onde, i.wpos.xz * 0.0023).rg - 0.5;
                float2 buv = (i.wpos.xz + largo2 * 50 - _SalentoBassoRect.xy) * _SalentoBassoRect.zw;
                float basso = tex2D(_SalentoBasso, buv).r * step(1e-9, _SalentoBassoRect.z) * step(_Passo.x, 1.01);
                float3 chiara = lerp(_Color.rgb, lerp(float3(0.05, 0.56, 0.62), float3(0.36, 0.80, 0.76), smoothstep(0.55, 1.0, basso)), smoothstep(0.05, 0.6, basso));
                float prateria = smoothstep(0.08, 0.20, largo2.x + (b.x - 0.5) * 0.25) * smoothstep(0.10, 0.35, basso) * (1 - smoothstep(0.62, 0.85, basso));
                chiara = lerp(chiara, float3(0.03, 0.30, 0.38), prateria * 0.75);
                float alfa = lerp(_Color.a, 0.30, smoothstep(0.45, 1.0, basso) * (1 - prateria * 0.6));

                float3 col = lerp(chiara, lerp(_Fondo.rgb, chiara, basso * 0.5), saturate(fres * 1.4)) * luce;
                col += luce * smoothstep(0.66, 0.78, a.r * 0.5 + b.g * 0.5) * 0.10;         // creste più chiare

                // il cielo riflesso; da lontano si vede il fianco delle onde, che guarda un po' più in alto
                float3 R = reflect(-V, N);
                R.y = abs(R.y) + 0.03 + 0.10 * lontano;
                R = normalize(R);
                float3 cielo = cieloAlone(cieloSfumatura(R.y), saturate(dot(R, _CieloSole.xyz)));
                // le nuvole su onde più calme: con quelle vere si accartocciano in tanti anellini
                float3 Q = reflect(-V, normalize(float3(lunghe.x * 0.10, 1, lunghe.y * 0.10)));
                float gradi = asin(saturate(abs(Q.y))) * 57.29578;
                float2 nube = tex2Dlod(_CieloNuvole, float4(atan2(Q.x, Q.z) * 0.1591549 + _CieloVento.x, min(gradi / 45, 0.99), 0, 0)).rg;
                cielo = lerp(cielo, lerp(_CieloOmbra.rgb, _CieloLuce.rgb, nube.r), nube.g * _CieloLuce.w * 0.55 * (1 - lontano) * (1 - smoothstep(30, 44, gradi)));
                cielo = lerp(cielo, (_CieloOmbra.rgb + _CieloLuce.rgb) * 0.5, _CieloOmbra.w * 0.6);
                cielo = lerp(unity_FogColor.rgb, cielo, _CieloBasso.w);                     // senza cielo (anteprime) la nebbia
                col = lerp(col, cielo, saturate(fres * 0.80 + 0.03));

                // scia del sole, o della luna quando il sole è sotto: le onde inclinate giuste fanno da specchio
                float disole = step(0.001, _CieloSole.w);
                float3 astro = lerp(_CieloLuna.xyz, _CieloSole.xyz, disole);
                float3 H = normalize(astro + V);
                float2 manca = H.xz / max(H.y, 0.05) - pend;                                // quanto manca all'inclinazione giusta
                float largo = lerp(0.0035, 0.045, saturate(quanto / 300));                   // lontano le onde si mescolano: scia più larga e liscia
                float specchio = exp(-dot(manca, manca) / largo) * (0.40 + 1.3 * pow(1 - saturate(dot(V, H)), 3)) * lerp(1.5, 0.8, saturate(quanto / 300));
                specchio *= lerp(_CieloLuna.w, _CieloSole.w, disole);                       // niente scia se l'astro è coperto
                float3 tinta = lerp(float3(0.62, 0.70, 0.85) * 0.80, lerp(_CieloBagliore.rgb, cieloOro(), 0.55), disole);
                col += tinta * specchio;

                fixed4 o = fixed4(saturate(col), lerp(alfa, 1, saturate(fres * lerp(1.6, 1.0, basso) + specchio)));
                UNITY_APPLY_FOG(i.fogCoord, o);
                return o;
            }
            ENDCG
        }
    }
    FallBack "Transparent/Diffuse"
}
