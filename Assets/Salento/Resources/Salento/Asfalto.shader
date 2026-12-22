// Asfalto con i difetti sparsi a caso: il mondo è diviso in celle (tre griglie girate e di passo diverso) e in ogni
// cella si tira a sorte se c'è un difetto, quale (foglio 8 x 4 di Tools/genera_texture_suoli.py), dove, quanto grande,
// girato come e quanto marcato. Il "caso" dipende solo dal punto: tornando in una via si ritrovano le stesse buche.
// Stessa luce di Salento/Mondo (diffuso stile PS2, ombre, nebbia, lampioni di notte).
Shader "Salento/Asfalto"
{
    Properties
    {
        _Color ("Colore", Color) = (1, 1, 1, 1)
        _MainTex ("Texture", 2D) = "white" {}
        [Normal] _BumpMap ("Rilievo", 2D) = "bump" {}
        _BumpScale ("Forza rilievo", Float) = 1
        _EmissionColor ("Emissione", Color) = (0, 0, 0, 1)
        _Difetti ("Foglio dei difetti", 2D) = "white" {}
        _Quanti ("Quanti difetti", Range(0, 1)) = 0.4
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 200

        CGPROGRAM
        #pragma surface surf Lambert fullforwardshadows
        #pragma target 3.0

        sampler2D _MainTex;
        sampler2D _BumpMap;
        sampler2D _Difetti;
        float _BumpScale;
        float _Quanti;
        fixed4 _Color;
        fixed4 _EmissionColor;

        sampler2D _SalentoLuce;       // mappa di luce dei lampioni (vista dall'alto)
        float4 _SalentoLuceRect;      // xy = angolo in basso (x, z), zw = 1 / lato in metri
        float4 _SalentoLuceTerra;     // x = quota base, y = escursione (G 0..1 -> quota), z = raggio della luce, w = celle per lato
        float4 _SalentoLuceColore;    // colore e forza della luce al sodio
        float _SalentoLampade;        // 0 giorno .. 1 notte

        struct Input { float2 uv_MainTex; float3 worldPos; float3 worldNormal; INTERNAL_DATA };

        // tre numeri a caso fra 0 e 1 da una cella (Hoskins, "hash without sine")
        float3 caso(float2 p, float seme)
        {
            float3 a = frac(float3(p.x, p.y, p.x) * float3(0.1031, 0.1030, 0.0973) + seme);
            a += dot(a, a.yxz + 33.33);
            return frac((a.xxy + a.yzz) * a.zyx);
        }

        // zone di una sessantina di metri tenute meglio o peggio
        float zona(float2 w)
        {
            float2 p = w / 60.0, i = floor(p), f = p - i;
            f = f * f * (3 - 2 * f);
            return lerp(lerp(caso(i, 0.5).x, caso(i + float2(1, 0), 0.5).x, f.x),
                        lerp(caso(i + float2(0, 1), 0.5).x, caso(i + float2(1, 1), 0.5).x, f.x), f.y);
        }

        // Quanto scurire l'asfalto nel punto w (metri) per i difetti di una griglia. 'giro' = seno e coseno della griglia,
        // 'misura' = difetto più piccolo e più grande in metri (mai più della cella), 'tipi' = prima casella e quante.
        float griglia(float2 w, float2 dx, float2 dy, float cella, float2 giro, float2 misura, float2 tipi, float quanti, float seme)
        {
            float2 p = float2(w.x * giro.y - w.y * giro.x, w.x * giro.x + w.y * giro.y) / cella;
            float2 id = floor(p);
            float3 a = caso(id, seme), b = caso(id, seme + 0.37);
            float c = caso(id, seme + 0.71).x;
            // la zona si legge al centro della cella: punto per punto taglierebbe a metà le toppe sul confine
            float2 m0 = (id + 0.5) * cella;
            float prob = saturate(_Quanti * lerp(0.5, 1.5, zona(float2(m0.x * giro.y + m0.y * giro.x, m0.y * giro.y - m0.x * giro.x)))) * quanti;
            float lato = lerp(misura.x, misura.y, lerp(a.y * a.y, a.y, _Quanti));   // più spesso piccoli dove la via è buona
            float2 q = (p - id - 0.5) * cella - (b.xy - 0.5) * (cella - lato);
            float s, k;
            sincos(b.z * 6.2832, s, k);
            float2 lungo = float2(1, a.z < 0.5 ? 1 : -1) / lato;           // metà sono allo specchio
            q = float2(q.x * k - q.y * s, q.x * s + q.y * k) * lungo;
            // la derivata si prende dal punto nel mondo, che è continuo: fra una cella e l'altra non resta la riga
            float2x2 m = float2x2(k * giro.y - s * giro.x, -k * giro.x - s * giro.y, s * giro.y + k * giro.x, k * giro.y - s * giro.x);
            const float2 foglio = float2(0.125, 0.25);
            float2 gx = mul(m, dx) * lungo * foglio, gy = mul(m, dy) * lungo * foglio;
            float n = tipi.x + min(floor(c * tipi.y), tipi.y - 1);
            float2 casella = float2(fmod(n, 8), 3 - floor(n / 8));
            float t = tex2Dgrad(_Difetti, (casella + saturate(q + 0.5)) * foglio, gx, gy).g * 1.25;
            float dentro = saturate((0.5 - length(q)) * 25) * step(a.x, prob);
            return lerp(1, t, dentro * lerp(0.55, 1, frac(c * 7.3)));
        }

        float rovina(float2 w)
        {
            float2 dx = ddx(w), dy = ddy(w);
            return griglia(w, dx, dy, 13.0, float2(0.3894, 0.9211), float2(4.0, 11.0), float2(0, 12), 1, 0.11)       // rappezzi e scavi
                 * griglia(w, dx, dy, 5.3, float2(0.8415, 0.5403), float2(1.2, 4.2), float2(12, 8), 0.45, 0.23)   // buche tappate
                 * griglia(w, dx, dy, 9.7, float2(0.1494, 0.9888), float2(4.5, 9.6), float2(20, 12), 0.85, 0.31); // crepe
        }

        void surf (Input IN, inout SurfaceOutput o)
        {
            fixed4 c = tex2D(_MainTex, IN.uv_MainTex) * _Color;
            o.Albedo = c.rgb * rovina(IN.worldPos.xz);
            o.Alpha = c.a;
            o.Normal = UnpackScaleNormal(tex2D(_BumpMap, IN.uv_MainTex), _BumpScale);

            float luce = 0;
            if (_SalentoLampade > 0.001)
            {
                float2 uv = (IN.worldPos.xz - _SalentoLuceRect.xy) * _SalentoLuceRect.zw;
                float4 L = tex2D(_SalentoLuce, uv);
                float dentro = step(0, uv.x) * step(uv.x, 1) * step(0, uv.y) * step(uv.y, 1);
                float raggio = _SalentoLuceTerra.z;
                float2 cella = (floor(uv * _SalentoLuceTerra.w) + 0.5) / _SalentoLuceTerra.w;
                float2 xz = _SalentoLuceRect.xy + cella / _SalentoLuceRect.zw + (L.ba * 2 - 1) * raggio;
                float3 lanterna = float3(xz.x, _SalentoLuceTerra.x + L.g * _SalentoLuceTerra.y, xz.y);
                float3 d = lanterna - IN.worldPos;
                float dist = length(d) + 1e-3;
                float att = saturate(1 - dist / raggio); att *= att;
                float3 n = WorldNormalVector(IN, o.Normal);
                float ndl = saturate((dot(n, d / dist) + 0.3) / 1.3);   // un filo di luce anche di sbieco
                luce = L.r * att * ndl * dentro * _SalentoLampade * 1.6;
            }
            o.Emission = o.Albedo * _SalentoLuceColore.rgb * luce + _EmissionColor.rgb;
        }

        ENDCG
    }
    FallBack "Legacy Shaders/Diffuse"
}
