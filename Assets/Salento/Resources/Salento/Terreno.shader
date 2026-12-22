// Terreno del Salento: terra rossa più gli altri suoli veri (incolto, sottobosco, sabbia, roccia), mescolati
// leggendo dall'alto la mappa dell'uso del suolo (Suolo.cs, un texel ogni 25 m) con i bordi rotti da un rumore:
// niente quadretti. I campi coltivati (160 m) hanno ognuno la sua tinta, e i seminativi la loro terra.
// Il rumore è una texture 128x128 a caso: un texel largo s metri si ottiene campionando a 1 / (128 s).
// Un rumore largo cambia il tono ogni qualche decina di metri, così la texture non sembra piastrellata.
// Stessa luce di Salento/Mondo (diffuso stile PS2, ombre, nebbia, lampioni di notte).
Shader "Salento/Terreno"
{
    Properties
    {
        _Color ("Colore", Color) = (1, 1, 1, 1)
        _MainTex ("Terra rossa", 2D) = "white" {}
        _Campo ("Seminativo", 2D) = "white" {}
        _Incolto ("Incolto", 2D) = "white" {}
        _Bosco ("Sottobosco", 2D) = "white" {}
        _Sabbia ("Sabbia", 2D) = "white" {}
        _Roccia ("Roccia", 2D) = "white" {}
        _Rumore ("Rumore", 2D) = "gray" {}
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 200

        CGPROGRAM
        #pragma surface surf Lambert fullforwardshadows
        #pragma target 3.0

        sampler2D _MainTex, _Campo, _Incolto, _Bosco, _Sabbia, _Roccia, _Rumore;
        fixed4 _Color;

        sampler2D _SalentoSuolo;      // R incolto, G sottobosco, B sabbia, A roccia (macchia = mezzo R e mezzo G)
        float4 _SalentoSuoloRect;     // xy = angolo in basso (x, z), zw = 1 / lato in metri
        sampler2D _SalentoCampi;      // un texel per campo: R seminativo, G tinta del campo
        float4 _SalentoCampiRect;

        sampler2D _SalentoLuce;
        float4 _SalentoLuceRect;
        float4 _SalentoLuceTerra;
        float4 _SalentoLuceColore;
        float _SalentoLampade;

        struct Input { float2 uv_MainTex; float3 worldPos; float3 worldNormal; };

        // La stessa texture due volte, la seconda girata e spostata (stessa grandezza: da vicino resta nitida),
        // mescolate a chiazze: dall'alto non si vede più la griglia delle piastrelle che si ripetono.
        fixed3 sparsa(sampler2D t, float2 uv, float k)
        {
            float2 uv2 = float2(uv.x * 0.80 - uv.y * 0.60, uv.x * 0.60 + uv.y * 0.80) + float2(0.37, 0.61);
            return lerp(tex2D(t, uv).rgb, tex2D(t, uv2).rgb, k);
        }

        void surf (Input IN, inout SurfaceOutput o)
        {
            float2 w = IN.worldPos.xz;
            float largo = tex2D(_Rumore, w * 0.000078).r;                 // macchie da ~100 m
            float chiazze = tex2D(_Rumore, w * 0.00031).b;               // chiazze da ~25 m
            float2 ampio = tex2D(_Rumore, w * 0.00013).rg - 0.5;         // ~60 m: sposta i bordi di molto
            float2 medio = tex2D(_Rumore, w * 0.00039).gb - 0.5;          // ~20 m: li rende ondulati
            float fine = tex2D(_Rumore, w * 0.0026).r - 0.5;              // ~3 m: li sfrangia
            float grana = tex2D(_Rumore, w * 0.0078).g - 0.5;             // ~1 m: grana

            float2 sposta = ampio * 90 + medio * 46;
            float4 m = tex2D(_SalentoSuolo, (w + sposta - _SalentoSuoloRect.xy) * _SalentoSuoloRect.zw);
            // bordi fra i suoli netti e frastagliati (prima sfumavano in nuvole larghe metri)
            m = saturate((m - 0.5) * 5.0 + 0.5 + fine * 2.2 + grana * 1.2 + (chiazze - 0.5) * 0.9);
            float4 f = tex2D(_SalentoCampi, (w + medio * 10 + fine * 3 - _SalentoCampiRect.xy) * _SalentoCampiRect.zw);

            float2 uv = w * 0.11;
            float misto = smoothstep(0.3, 0.7, chiazze + fine * 0.3);
            fixed3 c = sparsa(_MainTex, IN.uv_MainTex, misto);
            fixed3 campo = sparsa(_Campo, uv, misto);
            c = lerp(c, campo, f.r * 0.8);
            c *= lerp(0.8, 1.14, f.g);
            // Campagna: non solo terra nuda. Dove la mappa dice coltura (nessun altro suolo): un seminativo su tre è
            // verde (grano in erba, foraggio), lungo i confini dei campi (160 m, come CountrysideGenerator.Campo)
            // corre una striscia d'erba e in mezzo il muretto a secco, con qualche varco.
            float coltura = 1 - saturate(max(max(m.r, m.g), max(m.b, m.a)) * 2);
            // non c'è una texture d'erba: il verde prende la grana da quella del campo
            fixed3 erbaTex = fixed3(0.36, 0.43, 0.19) * (0.45 + dot(campo, fixed3(0.4, 0.4, 0.4)) * 1.5) * (0.85 + chiazze * 0.3);
            float verde = smoothstep(0.6, 0.68, f.g) * f.r * coltura;
            c = lerp(c, erbaTex, verde * 0.9);
            float2 nelCampo = frac((w + medio * 10 + fine * 3) / 160.0) * 160.0;
            float confine = min(min(nelCampo.x, 160 - nelCampo.x), min(nelCampo.y, 160 - nelCampo.y));
            float erba = (1 - smoothstep(1.2, 4.5 + chiazze * 4, confine)) * coltura;
            c = lerp(c, erbaTex * fixed3(1.05, 0.95, 0.8), erba * 0.7);
            // da vicino il muretto è vero (Campi.cs, stesso percorso): dipinto solo dove quello non si disegna più
            float muretto = (1 - smoothstep(0.45, 0.7, confine)) * coltura * step(0.3, largo)
                * smoothstep(260, 330, distance(IN.worldPos, _WorldSpaceCameraPos));
            c = lerp(c, sparsa(_Roccia, uv * 3, misto) * (1.05 + grana * 0.5), muretto);
            c = lerp(c, tex2D(_Incolto, uv).rgb, m.r);
            c = lerp(c, tex2D(_Bosco, uv).rgb, m.g);
            // a pelo d'acqua e sui pendii ripidi la terra rossa non c'è: scoglio (la sabbia della mappa resta sabbia)
            float riva = saturate((1.3 - IN.worldPos.y + fine * 0.8) / 0.9);
            float ripido = saturate((0.93 - IN.worldNormal.y) * 9 + fine);
            fixed3 roccia = sparsa(_Roccia, uv, misto);
            // sulle scarpate la roccia vista dall'alto si stirava a righe: lì si proietta di fianco
            float3 an = abs(IN.worldNormal);
            float2 fianco = (an.x > an.z ? IN.worldPos.zy : IN.worldPos.xy) * 0.11;
            roccia = lerp(roccia, sparsa(_Roccia, fianco, misto), saturate((0.9 - IN.worldNormal.y) * 6));
            c = lerp(c, roccia, riva);
            c = lerp(c, tex2D(_Sabbia, uv).rgb, m.b);
            c = lerp(c, roccia, max(m.a, ripido));
            c *= lerp(0.74, 1.16, largo) * lerp(0.86, 1.1, chiazze) * (1 + grana * 0.12);
            // finto rilievo: le facce del terreno sono piane (25 m), qui il rumore fa da gobbe e solchi di qualche
            // metro, chiari verso il sole e scuri dall'altra parte. Solo colore: collisioni e strade non cambiano.
            float2 ruv = w * 0.0026;
            float gx = tex2D(_Rumore, ruv + float2(0.0078, 0)).r - 0.5 - fine;
            float gz = tex2D(_Rumore, ruv + float2(0, 0.0078)).r - 0.5 - fine;
            float3 sole = normalize(_WorldSpaceLightPos0.xyz);
            c *= 1 - clamp((gx * sole.x + gz * sole.z) * 1.8, -0.28, 0.28) * (1 - riva);
            o.Albedo = c * _Color.rgb;
            o.Alpha = 1;

            float luce = 0;
            if (_SalentoLampade > 0.001)
            {
                float2 luv = (IN.worldPos.xz - _SalentoLuceRect.xy) * _SalentoLuceRect.zw;
                float4 L = tex2D(_SalentoLuce, luv);
                float dentro = step(0, luv.x) * step(luv.x, 1) * step(0, luv.y) * step(luv.y, 1);
                float raggio = _SalentoLuceTerra.z;
                float2 cella = (floor(luv * _SalentoLuceTerra.w) + 0.5) / _SalentoLuceTerra.w;
                float2 xz = _SalentoLuceRect.xy + cella / _SalentoLuceRect.zw + (L.ba * 2 - 1) * raggio;
                float3 lanterna = float3(xz.x, _SalentoLuceTerra.x + L.g * _SalentoLuceTerra.y, xz.y);
                float3 d = lanterna - IN.worldPos;
                float dist = length(d) + 1e-3;
                float att = saturate(1 - dist / raggio); att *= att;
                float ndl = saturate((dot(IN.worldNormal, d / dist) + 0.3) / 1.3);
                luce = L.r * att * ndl * dentro * _SalentoLampade * 1.6;
            }
            o.Emission = o.Albedo * _SalentoLuceColore.rgb * luce;
        }

        ENDCG
    }
    FallBack "Legacy Shaders/Diffuse"
}
