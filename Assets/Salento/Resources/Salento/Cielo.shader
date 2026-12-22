// Cielo: sfumatura dall'orizzonte allo zenit, nuvole di bel tempo, veli e coltre, sole, luna e stelle.
// I colori li decide World/Cielo.cs secondo l'ora e il meteo; le nuvole le disegna Tools/genera_cielo.py.
// All'orizzonte il colore è quello della nebbia: palazzi e colline lontani ci si perdono dentro.
Shader "Salento/Cielo"
{
    Properties
    {
        _Nuvole ("Giro d'orizzonte 360 x 45 gradi (R luce, G copertura)", 2D) = "black" {}
        _Velo ("Visto da sotto, si ripete (R veli, G coltre)", 2D) = "black" {}
    }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "UnityCG.cginc"

            sampler2D _Nuvole;
            sampler2D _Velo;
            float4 _CieloAlto;       // colore allo zenit; w = stelle
            float4 _CieloMezzo;      // colore a mezza altezza
            float4 _CieloBasso;      // colore all'orizzonte (= nebbia)
            float4 _CieloBagliore;   // alone attorno al sole; w = forza
            float4 _CieloLuce;       // parti illuminate delle nuvole; w = quante nuvole di bel tempo
            float4 _CieloOmbra;      // parti in ombra; w = quanta coltre (0 niente, 1 cielo chiuso)
            float4 _CieloSole;       // verso il sole; w = quanto si vede il disco
            float4 _CieloLuna;       // verso la luna; w = quanto si vede
            float4 _CieloVento;      // x giro delle nuvole, yz scorrimento di veli e coltre, w quantità di veli

            struct v2f { float4 pos : SV_POSITION; float3 dir : TEXCOORD0; };

            v2f vert (appdata_base v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.dir = mul((float3x3)unity_ObjectToWorld, v.vertex.xyz);
                return o;
            }

            float caso (float3 p)
            {
                p = frac(p * 0.3183099 + 0.1);
                p *= 17.0;
                return frac(p.x * p.y * p.z * (p.x + p.y + p.z));
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float3 d = normalize(i.dir);
                float h = d.y;
                float gradi = asin(clamp(h, -1.0, 1.0)) * 57.29578;
                float verso = saturate(dot(d, _CieloSole.xyz));

                float3 c = lerp(_CieloMezzo.rgb, _CieloAlto.rgb, smoothstep(0.15, 0.80, h));
                c = lerp(_CieloBasso.rgb, c, smoothstep(0.03, 0.36, h));

                // stelle: una ogni tanto in una griglia, spente vicino all'orizzonte
                if (_CieloAlto.w > 0.01)
                {
                    float3 q = d * 85.0;
                    float3 cella = floor(q);
                    float n = caso(cella);
                    float punto = (1.0 - smoothstep(0.0, 0.30, length(frac(q) - 0.5))) * step(0.962, n);
                    c += punto * (0.35 + 0.65 * frac(n * 91.7)) * _CieloAlto.w * smoothstep(0.08, 0.35, h) * float3(0.85, 0.90, 1.0);
                }

                // alone del sole (al tramonto accende tutto un lato del cielo), poi i dischi
                float sopra = smoothstep(-0.01, 0.07, h);
                float alone = pow(verso, 5.0) * 0.35 + pow(verso, 40.0) * 0.40;
                c += _CieloBagliore.rgb * _CieloBagliore.w * alone * sopra * (1.0 - c * 0.6);
                float3 oro = lerp(float3(1.0, 0.92, 0.66), float3(1.0, 1.0, 0.97), smoothstep(0.10, 0.40, _CieloSole.y));   // basso è dorato
                float vampa = saturate(pow(verso, 120.0) * 0.22 + pow(verso, 500.0) * 0.50 + pow(verso, 2500.0) * 0.60) * saturate(_CieloBagliore.w * 1.6);
                float disco = (1.0 - smoothstep(0.014, 0.027, length(d - _CieloSole.xyz))) * _CieloSole.w;
                c = lerp(c, oro, max(vampa, disco) * sopra);
                float rl = length(d - _CieloLuna.xyz);
                float luna = (1.0 - smoothstep(0.0195, 0.0225, rl)) * _CieloLuna.w * sopra;
                float macchie = 0.80 + 0.20 * tex2Dlod(_Velo, float4(d.xz * 9.0 + d.yy * 7.0, 0, 0)).g;
                c += float3(0.30, 0.38, 0.55) * (1.0 - smoothstep(0.0, 0.30, rl)) * 0.30 * _CieloLuna.w * sopra;
                c = lerp(c, float3(0.93, 0.94, 0.88) * macchie, luna);

                // veli alti e coltre: un soffitto curvo sopra la testa
                float2 uv = d.xz / (max(h, 0.0) + 0.16) * 0.26;
                float veli = smoothstep(0.52, 0.95, tex2D(_Velo, uv * 0.8 + _CieloVento.yz).r) * _CieloVento.w * smoothstep(0.10, 0.40, h);
                c = lerp(c, _CieloLuce.rgb, veli);
                float2 uc = uv + _CieloVento.yz * 1.7;
                float2 versoLuce = _CieloSole.xz * 0.05;
                float g0 = tex2D(_Velo, uc).g * 0.68 + tex2D(_Velo, uc * 2.7 + 0.37).g * 0.32;
                float g1 = tex2D(_Velo, uc + versoLuce).g * 0.68 + tex2D(_Velo, (uc + versoLuce) * 2.7 + 0.37).g * 0.32;
                float soglia = lerp(0.95, -0.10, _CieloOmbra.w);
                float coltre = smoothstep(soglia, soglia + 0.30, g0) * smoothstep(0.02, 0.20, h);
                float rilievo = saturate(0.42 + (g0 - g1) * 2.2 + (0.5 - g0) * 0.5);
                c = lerp(c, lerp(_CieloOmbra.rgb, _CieloLuce.rgb, rilievo), coltre * 0.94);

                // nuvole di bel tempo, tutt'intorno
                float4 nv = tex2Dlod(_Nuvole, float4(atan2(d.x, d.z) * 0.1591549 + _CieloVento.x, clamp(gradi / 45.0, 0.004, 0.996), 0, 0));
                float copre = nv.g * _CieloLuce.w * smoothstep(1.5, 5.0, gradi) * (1.0 - smoothstep(37.0, 44.0, gradi));
                float luce = nv.r * (1.0 - 0.22 * verso * verso);                                    // davanti al sole si vedono in controluce
                float3 nube = lerp(_CieloOmbra.rgb, _CieloLuce.rgb, luce);
                nube += _CieloBagliore.rgb * _CieloBagliore.w * pow(verso, 14.0) * (1.0 - copre * 0.75) * 0.6;   // e col bordo acceso
                nube = lerp(_CieloBasso.rgb, nube, smoothstep(0.0, 16.0, gradi) * 0.75 + 0.25);       // le più lontane nella foschia
                c = lerp(c, nube, copre);

                c = lerp(_CieloBasso.rgb, c, smoothstep(0.0, 0.05, h));                               // sotto l'orizzonte solo nebbia
                return fixed4(saturate(c), 1.0);
            }
            ENDCG
        }
    }
    Fallback Off
}
