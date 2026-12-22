// Muri delle case con crepe, intonaco caduto, vernice sfogliata e macchie d'umido sparsi a caso, diversi da casa a casa.
// Ogni casa ha un suo numero nella coordinata u della texture (multipli di 8, li mette OsmTownBuilder.Casa) e ogni piano
// un suo numero nella v: la texture si ripete e non cambia, ma il "caso" sì. Sotto u = 8 (parapetti, camini, oggetti)
// niente difetti. L'alfa della facciata dice dove si può: 1 intonaco, 0,5 pietra a vista, 0 finestre e porte.
// I disegni stanno in muro_difetti (foglio 8 x 8 di Tools/genera_texture_suoli.py): rosso = muro sotto, verde = scuro o
// chiaro, blu = vernice vecchia. Stessa luce di Salento/Mondo (diffuso stile PS2, ombre, nebbia, lampioni di notte).
Shader "Salento/Facciata"
{
    Properties
    {
        _Color ("Colore", Color) = (1, 1, 1, 1)
        _MainTex ("Texture", 2D) = "white" {}
        [Normal] _BumpMap ("Rilievo", 2D) = "bump" {}
        _BumpScale ("Forza rilievo", Float) = 1
        _EmissionColor ("Emissione", Color) = (0, 0, 0, 1)
        _Difetti ("Foglio dei difetti", 2D) = "white" {}
        _Sotto ("Muro sotto l'intonaco", 2D) = "white" {}
        _Celle ("Campate e piani in una texture", Vector) = (2, 4, 0, 0)
        _Quanti ("Quanti: caduto, vernice, crepe, macchie", Vector) = (0, 0, 0, 0)
        _Muro ("Colore del muro", Color) = (1, 1, 1, 1)
        _Vecchia1 ("Vernice vecchia", Color) = (1, 1, 1, 1)
        _Vecchia2 ("Vernice ancora più vecchia", Color) = (1, 1, 1, 1)
        _Seme ("Seme", Float) = 0
        _Vernice ("Vernice di una casa precisa, sul solo intonaco", Color) = (1, 1, 1, 1)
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
        sampler2D _Sotto;
        float _BumpScale;
        float _Seme;
        float4 _Celle;
        float4 _Quanti;
        fixed4 _Color;
        fixed4 _EmissionColor;
        fixed4 _Muro;
        fixed4 _Vecchia1;
        fixed4 _Vecchia2;
        fixed4 _Vernice;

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

        // Un difetto per cella (una campata per un piano, circa 3,8 m): rosso, verde e blu del foglio, e nell'ultimo numero
        // un altro tiro a sorte. 'sposta' = griglia spostata di mezza campata, 'misura' = lato più piccolo e più grande
        // rispetto alla cella, 'riga' = prima riga del foglio. Niente difetto: (0, 0.8, 0, 0).
        float4 difetto(float2 cella, float2 dx, float2 dy, float sposta, float2 misura, float riga, float prob, float seme)
        {
            float2 p = cella + float2(sposta, 0);
            float2 id = floor(p);
            float3 a = caso(id, seme + _Seme), b = caso(id, seme + _Seme + 0.37);
            float lato = lerp(misura.x, misura.y, a.y);
            float2 lungo = float2(a.z < 0.5 ? 1 : -1, 1) / lato;           // metà sono allo specchio
            float2 q = (p - id - 0.5 - (b.xy - 0.5) * (1 - lato)) * lungo;
            float n = min(floor(b.z * 16), 15);
            float2 casella = float2(fmod(n, 8), 7 - riga - floor(n / 8));
            float3 t = tex2Dgrad(_Difetti, (casella + saturate(q + 0.5)) * 0.125, dx * lungo * 0.125, dy * lungo * 0.125).rgb;
            float c = step(max(abs(q.x), abs(q.y)), 0.49) * step(a.x, prob);
            return float4(lerp(float3(0, 0.8, 0), t, c), frac(a.x * 91.7));
        }

        fixed3 rovina(fixed3 c, float parete, float2 uv, float2 cella, float2 dx, float2 dy, float lontano)
        {
            // la fortuna della casa: qualcuna quasi pulita, qualcuna molto più malmessa delle altre
            float3 casa = caso(float2(floor(uv.x * 0.125 + 0.002), 3), 0.83);
            float4 prob = saturate(_Quanti * lerp(0.25, 1.75, casa.x));
            float4 v = difetto(cella, dx, dy, 0.0, float2(0.45, 0.98), 2, prob.y, 0.11);    // vernice sfogliata
            float4 i = difetto(cella, dx, dy, 0.5, float2(0.30, 0.85), 0, prob.x, 0.23);    // intonaco caduto fra le finestre
            float4 j = difetto(cella, dx, dy, 0.0, float2(0.25, 0.60), 0, prob.x * 0.6, 0.31);
            float4 k = difetto(cella, dx, dy, 0.25, float2(0.40, 0.85), 4, prob.z, 0.47);   // crepe
            float4 m = difetto(cella, dx, dy, 0.5, float2(0.55, 0.98), 6, prob.w, 0.59);    // macchie
            float intonaco = saturate(parete * 4 - 3) * lontano, muro = saturate(parete * 2.5) * lontano;

            c *= 1 + (casa.y - 0.5) * 0.06 * muro;
            c = lerp(c, c / max(_Muro.rgb, 0.05) * (v.w < 0.5 ? _Vecchia1.rgb : _Vecchia2.rgb), v.b * intonaco);
            float buco = max(i.r, j.r) * intonaco;
            c = lerp(c, tex2Dgrad(_Sotto, cella, dx, dy).rgb * 0.92, buco);
            float ombra = lerp(1, v.g * i.g * j.g * 1.953125, intonaco) * lerp(1, k.g * 1.25, muro);
            float umido = lerp(1, m.g * 1.25, muro * (1 - 0.6 * buco));
            return c * ombra * (1 + (umido - 1) * float3(0.92, 0.96, 1.10));                // l'umido è un po' giallo
        }

        void surf (Input IN, inout SurfaceOutput o)
        {
            fixed4 c = tex2D(_MainTex, IN.uv_MainTex);
            c.rgb *= lerp(fixed3(1, 1, 1), _Vernice.rgb, saturate(c.a * 4 - 3));
            // da lontano i difetti non si vedono più: si spengono piano e non si calcolano
            float lontano = saturate((170 - distance(IN.worldPos, _WorldSpaceCameraPos)) / 50) * step(7.98, IN.uv_MainTex.x);
            float2 cella = IN.uv_MainTex * _Celle.xy, dx = ddx(cella), dy = ddy(cella);
            UNITY_BRANCH
            if (lontano > 0.001) c.rgb = rovina(c.rgb, c.a, IN.uv_MainTex, cella, dx, dy, lontano);
            o.Albedo = c.rgb * _Color.rgb;
            o.Alpha = 1;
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
