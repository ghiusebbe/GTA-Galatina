// Terreno del Salento: terra rossa più gli altri suoli veri (incolto, sottobosco, sabbia, roccia), mescolati
// leggendo dall'alto la mappa dell'uso del suolo (Suolo.cs, un texel ogni 25 m) con i bordi rotti da un rumore:
// niente quadretti. I campi coltivati (Campi.cs: misure e orientamento irregolari) hanno ognuno la sua tinta, e i
// seminativi la loro terra.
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
        _Falesia ("Calcare della costa", 2D) = "white" {}
        _Arenile ("Sabbia di spiaggia (R grana, G orme, B vento)", 2D) = "gray" {}
        _Rumore ("Rumore", 2D) = "gray" {}
        _Scarpata ("Scarpata dei ponti (0 = terreno)", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 200

        CGPROGRAM
        #pragma surface surf Lambert fullforwardshadows nolightmap
        #pragma target 3.0
        #pragma multi_compile_local _ SCOGLIERA SPIAGGIA

        sampler2D _MainTex, _Campo, _Incolto, _Bosco, _Sabbia, _Roccia, _Falesia, _Arenile, _Rumore;
        fixed4 _Color;
        float _Scarpata;              // 1 = terrapieno di un ponte (Viadotti.cs): in uv.x c'è l'altezza da terra, e salendo cresce l'erba

        // SCOGLIERA = scogli e falesie (Riva.cs, SalentoMaterials.Scogliera): sopra il terreno il calcare a strati, bagnato vicino
        // all'acqua; in uv.x c'è quanto è scoglio (0 = ancora terreno), in uv.y il buio delle grotte
        // SPIAGGIA = la sabbia (Spiagge.cs, SalentoMaterials.Spiaggia), all'asciutto e sul fondale; in uv.x c'è quanto è sabbia (0 = ancora
        // terreno), in uv.y quanto è duna con l'erba. _Falesia e _Arenile non servono mai insieme: le texture sono già al limite di 16
        sampler2D _SalentoSuolo;      // R incolto, G sottobosco, B sabbia, A roccia (macchia = mezzo R e mezzo G)
        float4 _SalentoSuoloRect;     // xy = angolo in basso (x, z), zw = 1 / lato in metri
        sampler2D _SalentoNatura;     // uguale ma fine (3,5 m) e solo dentro un paese: B = qui comanda questa mappa. Natura.cs
        float4 _SalentoNaturaRect;    // zw = 0 se la mappa non c'è
        sampler2D _SalentoCampi;      // 128 x 256 texel senza filtro: numeri a caso (metà bassa), contrade (metà alta). Campi.cs
        float4 _SalentoCampiRect;     // xy = prima contrada, z = lato in metri, w = 1 se la mappa c'è

        sampler2D _SalentoLuce;
        float4 _SalentoLuceRect;
        float4 _SalentoLuceTerra;
        float4 _SalentoLuceColore;
        float _SalentoLampade;

        struct Input { float2 uv_MainTex; float3 worldPos; float3 worldNormal; };

        // La stessa texture due volte, la seconda girata e spostata (stessa grandezza: da vicino resta nitida),
        // mescolate a chiazze: dall'alto non si vede più la griglia delle piastrelle che si ripetono. Da lontano la grana si
        // spegne (mip più piccole) e restano solo le chiazze.
        static float s_lontano = 0;
        fixed3 sparsa(sampler2D t, float2 uv, float k)
        {
            float2 uv2 = float2(uv.x * 0.80 - uv.y * 0.60, uv.x * 0.60 + uv.y * 0.80) + float2(0.37, 0.61);
            return lerp(tex2Dbias(t, float4(uv, 0, s_lontano)).rgb, tex2Dbias(t, float4(uv2, 0, s_lontano)).rgb, k);
        }

        // ---- campi: gli stessi conti di Campi.cs (Ognuno). Se cambi una formula, cambiala in tutti e due.
        float4 casoCampi(float a, float b)
        {
            return tex2Dlod(_SalentoCampi, float4(frac((a + 0.5) / 128.0), frac((b + 0.5) / 128.0) * 0.5, 0, 0));
        }
        float scartoCampi(float4 t) { return (t.r - 0.5) * 0.7; }

        // 1 se il pezzo di muretto in cui cade x (in pezzi, lungo la fila) c'è (Campi.Fila)
        float pezzoCampi(float x, float a, float b, float soglia)
        {
            float n = floor(x + 0.5);
            float4 t = casoCampi(n + a, b);
            if (x < n + scartoCampi(t)) t = casoCampi(n - 1.0 + a, b);
            return step(soglia, t.a);
        }

        // x = seminativo, y = tinta del campo, z = metri dal confine più vicino fra i campi,
        // w = metri dal confine della contrada; stradella = 1 se su quel confine corre una strada bianca (muretti a 3,4 m);
        // muro = metri dal muretto a secco più vicino (dove il pezzo manca, tanti): gli stessi di Campi.Muri
        float4 campi(float2 p, out float stradella, out float muro)
        {
            float2 g = p / _SalentoCampiRect.z - _SalentoCampiRect.xy, cella = floor(g);
            float3 s[9];                  // centri delle contrade attorno, rispetto al punto, e il loro seme
            float4 k = float4(0, 0, 0, 0);
            float3 qui = float3(0, 0, 0);
            float vicino = 1e9;
            int i;
            [unroll] for (i = 0; i < 9; i++)
            {
                float2 c = cella + float2(fmod((float)i, 3.0) - 1.0, floor(i / 3.0) - 1.0);
                float4 t = tex2Dlod(_SalentoCampi, float4((clamp(c.x, 0.0, 127.0) + 0.5) / 128.0, (clamp(c.y, 0.0, 127.0) + 128.5) / 256.0, 0, 0));
                s[i] = float3((c + 0.5 + (t.rg - 0.5) * 0.7 - g) * _SalentoCampiRect.z, floor(t.a * 255.0 + 0.5));
                float d = dot(s[i].xy, s[i].xy);
                if (d < vicino) { vicino = d; qui = s[i]; k = t; }
            }
            float bordo = 1e9;
            float3 accanto = qui;
            [unroll] for (i = 0; i < 9; i++)
            {
                float2 d = s[i].xy - qui.xy;
                float l = length(d);
                float b = l > 1.0 ? dot((s[i].xy + qui.xy) * 0.5, d) / l : 1e9;
                if (b < bordo) { bordo = b; accanto = s[i]; }
            }

            // muretto attorno alla contrada: c'è o non c'è a pezzi di 38 m lungo il confine
            float somma = accanto.z + qui.z;
            stradella = step(0.5, frac(somma * 0.618));
            float2 fuori = normalize(accanto.xy - qui.xy);
            float giro = step(fuori.x, 0.0);
            fuori = lerp(fuori, -fuori, giro);
            float muroBordo = pezzoCampi(dot(accanto.xy + qui.xy, float2(fuori.y, -fuori.x)) * 0.5 / 38.0,
                                         somma * 7.0 + giro * stradella * 31.0, somma * 3.0 + 60.0, 102.5 / 255.0);

            float seme = qui.z;
            float2 u;
            sincos(k.b * 3.14159265, u.y, u.x);
            float2 q = float2(-dot(qui.xy, u), -dot(qui.xy, float2(-u.y, u.x)));
            float4 misure = casoCampi(seme, 0);
            float alto = lerp(40.0, 95.0, misure.r), lungo = lerp(80.0, 190.0, misure.g);

            // striscia: il confine più vicino, poi quello dall'altra parte
            float y = q.y / alto, r = floor(y + 0.5);
            float4 t = casoCampi(r + seme * 5.0, seme + 1.0);
            float giu = r + scartoCampi(t), su;
            if (y < giu) { su = giu; r -= 1.0; t = casoCampi(r + seme * 5.0, seme + 1.0); giu = r + scartoCampi(t); }
            else su = r + 1.0 + scartoCampi(casoCampi(r + 1.0 + seme * 5.0, seme + 1.0));
            float striscia = min(y - giu, su - y) * alto;
            // il muretto sul confine lungo più vicino, a pezzi di 45 m
            float muroStriscia = pezzoCampi(q.x / 45.0, (y - giu < su - y ? r : r + 1.0) * 23.0, seme * 7.0 + 90.0, 140.5 / 255.0);

            // campo dentro la striscia
            float passo = lungo * (0.7 + 0.8 * t.g), x = q.x / passo + t.b, n = floor(x + 0.5), fila = seme * 3.0 + r * 11.0 + 40.0;
            t = casoCampi(n + r * 37.0, fila);
            giu = n + scartoCampi(t);
            if (x < giu) { su = giu; n -= 1.0; t = casoCampi(n + r * 37.0, fila); giu = n + scartoCampi(t); }
            else su = n + 1.0 + scartoCampi(casoCampi(n + 1.0 + r * 37.0, fila));
            float confine = min(striscia, min(x - giu, su - x) * passo);
            float oltre = lerp(1.0, step(3.4, bordo), stradella);          // non in mezzo alla stradella
            muro = min(lerp(1000, lerp(bordo, abs(bordo - 3.4), stradella), muroBordo), lerp(1000, striscia, muroStriscia * oltre));
            return float4(step(152.5 / 255.0, t.g), t.b, confine, bordo);
        }

        void surf (Input IN, inout SurfaceOutput o)
        {
            float2 w = IN.worldPos.xz;
            float occhio = distance(IN.worldPos, _WorldSpaceCameraPos);
            s_lontano = 2.5 * saturate((occhio - 60) / 300);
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
            // verde vero dentro un paese: quadretti da 3,5 m, con i bordi mossi di un paio di metri
            float2 nuv = (w + medio * 7 + fine * 2.5 - _SalentoNaturaRect.xy) * _SalentoNaturaRect.zw;
            float4 nat = tex2Dlod(_SalentoNatura, float4(nuv, 0, 0));
            float paese = _SalentoNaturaRect.z > 0 && all(abs(nuv - 0.5) < 0.5) ? smoothstep(0.35, 0.65, nat.b) : 0;
            nat = float4(nat.rg, 0, nat.a) / max(nat.b, 0.05);
            m = lerp(m, saturate((nat - 0.5) * 2.2 + 0.5 + fine * 1.3 + grana * 0.9 + (chiazze - 0.5) * 0.5) * float4(1, 1, 0, 1), paese);
            float cava = paese * smoothstep(0.5, 0.85, m.r * m.a);            // incolto e roccia insieme: il fondo bianco di una cava
            // fra un suolo e l'altro la terra rossa si intravede appena: sotto c'è sempre un po' d'erba secca
            m.r = max(m.r, 0.7 * paese * saturate(nat.r + nat.g + nat.a));
            float stradella, muro;
            float4 f = campi(w, stradella, muro);      // senza spostare niente: qui sopra ci sono i muretti veri
            f = lerp(float4(0, 0.5, 1000, 1000), f, _SalentoCampiRect.w);
            muro = lerp(1000, muro, _SalentoCampiRect.w);
            // e lì niente confini di campi, muretti dipinti e stradelle: quelli sono della campagna fra i paesi
            f = lerp(f, float4(0, 0.5, 1000, 1000), paese);
            muro = lerp(muro, 1000, paese);

            float2 uv = w * 0.11;
            float misto = smoothstep(0.3, 0.7, chiazze + fine * 0.3);
            #if defined(SCOGLIERA) || defined(SPIAGGIA)
            fixed3 c = sparsa(_MainTex, w * 0.05, misto);
            #else
            fixed3 c = sparsa(_MainTex, lerp(IN.uv_MainTex, w * 0.05, _Scarpata), misto);
            #endif
            fixed3 campo = sparsa(_Campo, uv, misto);
            // I campi sono rettangoli: perché da lontano non sembri una scacchiera, fra un campo e l'altro cambia poco il tono e
            // sopra passano chiazze che dei confini non sanno niente (terra più bruna, erba secca fra gli ulivi).
            float nuvola = chiazze * 0.55 + (medio.y + 0.5) * 0.3 + (ampio.x + 0.5) * 0.15 + fine * 0.25;    // 0-1, da 3 a 60 m, sfrangiata
            c = lerp(c, campo, saturate(f.r * 0.45 + smoothstep(0.35, 0.65, largo + ampio.y * 0.5) * 0.45));
            c *= lerp(0.92, 1.06, f.g);
            // Campagna: non solo terra nuda. Dove la mappa dice coltura (nessun altro suolo): un seminativo su tre è
            // verde (grano in erba, foraggio), lungo i confini dei campi corre una striscia d'erba e, su quelli lunghi,
            // in mezzo il muretto a secco a pezzi. Da vicino il muretto è vero (MurettiCampi) e qui restano due pietre a terra. Fra certe contrade c'è una stradella di terra battuta fra due muretti.
            float coltura = 1 - saturate(max(max(m.r, m.g), max(m.b, m.a)) * 2);
            // non c'è una texture d'erba: il verde prende la grana da quella del campo
            fixed3 erbaTex = lerp(fixed3(0.42, 0.40, 0.21), fixed3(0.31, 0.37, 0.18), nuvola) * (0.45 + dot(campo, fixed3(0.4, 0.4, 0.4)) * 1.3) * (0.85 + chiazze * 0.3);
            float verde = smoothstep(0.6, 0.68, f.g) * f.r * coltura;
            fixed3 incolto = sparsa(_Incolto, uv, misto);
            c = lerp(c, incolto, smoothstep(0.5, 0.72, nuvola) * coltura * (0.75 - 0.5 * f.r));
            c = lerp(c, erbaTex, verde * lerp(0.35, 0.9, smoothstep(0.22, 0.5, nuvola)));
            float lato = lerp(f.w, abs(f.w - 3.4), stradella);                      // confine della contrada, o orlo della stradella
            float oltre = lerp(1, step(3.4, f.w), stradella);
            float confine = min(lato, lerp(1000, f.z, oltre));
            float erba = (1 - smoothstep(1.2, 2.5 + nuvola * 8, confine + fine * 2 + medio.x * 2)) * coltura;
            // proprio sul confine l'erba copre del tutto: sotto cambia il campo e si vedrebbe una riga netta
            c = lerp(c, erbaTex * fixed3(0.98, 0.86, 0.74), erba * lerp(0.7, 1, saturate(1.8 - min(confine, f.w))));
            float muretto = (1 - smoothstep(0.45, 0.7, muro + fine * 0.3)) * coltura * (1 - _Scarpata) * lerp(0.3, 1, smoothstep(40, 130, occhio));
            c = lerp(c, sparsa(_Roccia, uv * 3, misto) * (1.05 + grana * 0.5), muretto);
            float battuta = (1 - smoothstep(1.5, 2.1, f.w + fine)) * smoothstep(0.15, 0.55, f.w + grana * 0.3) * stradella * coltura;
            c = lerp(c, fixed3(0.70, 0.63, 0.52) * (0.45 + dot(campo, fixed3(0.4, 0.4, 0.4))), battuta);   // due carreggiate di polvere chiara, erba in mezzo
            c = lerp(c, incolto, m.r);
            c = lerp(c, sparsa(_Bosco, uv, misto), m.g);
            // a pelo d'acqua e sui pendii ripidi la terra rossa non c'è: scoglio (la sabbia della mappa resta sabbia)
            float riva = saturate((1.3 - IN.worldPos.y + fine * 0.8) / 0.9);
            // ma non dietro le spiagge (la mappa letta senza spostare niente): lì il terreno arriva basso ed è erba secca e sabbia
            float arenile = smoothstep(0.02, 0.45, tex2D(_SalentoSuolo, (w + medio * 14 - _SalentoSuoloRect.xy) * _SalentoSuoloRect.zw).b) * (1 - paese);
            riva *= 1 - arenile;
            float ripido = saturate((0.93 - IN.worldNormal.y) * 9 + fine) * (1 - _Scarpata);
            fixed3 roccia = sparsa(_Roccia, uv, misto);
            // sulle scarpate la roccia vista dall'alto si stirava a righe: lì si proietta di fianco
            float3 an = abs(IN.worldNormal);
            float2 fianco = (an.x > an.z ? IN.worldPos.zy : IN.worldPos.xy) * 0.11;
            roccia = lerp(roccia, sparsa(_Roccia, fianco, misto), saturate((0.9 - IN.worldNormal.y) * 6));
            // da lontano le chiazze della texture si ripeterebbero in fila: si spengono nel loro tono medio
            roccia = lerp(roccia, fixed3(0.49, 0.455, 0.41), smoothstep(30, 170, occhio) * 0.85);
            c = lerp(c, roccia, riva);
            c = lerp(c, tex2D(_Sabbia, uv).rgb, m.b);
            c = lerp(c, lerp(incolto * fixed3(1.10, 1.06, 0.98), tex2D(_Sabbia, uv).rgb * fixed3(1.25, 1.22, 1.16), smoothstep(0.35, 0.62, nuvola)), arenile * 0.9);
            c = lerp(c, roccia, max(m.a * (1 - arenile), ripido));
            c = lerp(c, fixed3(0.62, 0.585, 0.505) * (0.76 + dot(sparsa(_Roccia, uv, misto), fixed3(0.2, 0.2, 0.2)) + nuvola * 0.26 + grana * 0.10), cava);
            #ifdef SCOGLIERA
            // costa: strati orizzontali di mezzo metro e più larghi, colature scure dall'alto; sulle cenge e dietro l'orlo resta il
            // terreno di sopra, a chiazze
            float scoglio = saturate((IN.uv_MainTex.x - 0.5) * 2.5 + 0.5 + fine * 1.2 + medio.y * 1.2 + (chiazze - 0.5));
            float di_lato = saturate((0.9 - IN.worldNormal.y) * 3);
            float lungo = (w.x + w.y) * 0.7;
            float quota = IN.worldPos.y + medio.x * 1.5 + ampio.y * 3;
            float strati = tex2D(_Rumore, float2(lungo * 0.00035, quota * 0.013)).g * 0.6 + tex2D(_Rumore, float2(lungo * 0.0002 + 0.4, quota * 0.0042)).b * 0.4 - 0.5;
            float colate = tex2D(_Rumore, float2(lungo * 0.0055, IN.worldPos.y * 0.0004)).r - 0.5;
            // le tre proiezioni (dall'alto, da est, da nord) sfumano una nell'altra: sugli spigoli niente tagli netti
            fixed3 parete = lerp(sparsa(_Falesia, IN.worldPos.xy * 0.11, misto), sparsa(_Falesia, IN.worldPos.zy * 0.11, misto), smoothstep(-0.2, 0.2, an.x - an.z + fine * 0.3));
            fixed3 calcare = lerp(sparsa(_Falesia, uv, misto), parete, smoothstep(0.85, 0.6, IN.worldNormal.y + fine * 0.1));
            calcare *= 1.22 + (strati * 0.75 + colate * 0.3) * di_lato + (chiazze - 0.5) * 0.25;
            calcare *= lerp(fixed3(1, 1, 1), fixed3(1.08, 0.97, 0.82), smoothstep(0.52, 0.75, largo + strati * 0.4));    // vene ocra
            float erboso = smoothstep(0.42, 0.62, nuvola) * smoothstep(1.5, 3.0, IN.worldPos.y) * (1 - m.a);
            c = lerp(c, calcare, scoglio * saturate(1 + di_lato * 1.5 - erboso));
            // l'onda bagna la roccia fino a mezzo metro (alghe, scura), gli spruzzi la ingrigiscono fino a due
            float onda = IN.worldPos.y + fine * 0.5 + medio.y * 0.5;
            fixed3 bagnato = lerp(fixed3(0.34, 0.33, 0.27), fixed3(0.80, 0.80, 0.80), smoothstep(-0.55, 0.15, onda));
            c *= lerp(fixed3(1, 1, 1), lerp(bagnato, fixed3(1, 1, 1), smoothstep(0.4, 2.2, onda)), scoglio);
            c *= lerp(fixed3(1, 1, 1), fixed3(0.13, 0.15, 0.17), IN.uv_MainTex.y);          // il buio delle grotte
            #endif
            float liscio = 0;                                                           // la sabbia non prende le macchie di tono della campagna
            #ifdef SPIAGGIA
            liscio = saturate((IN.uv_MainTex.x - 0.5) * 2.4 + 0.5 + (fine * 1.2 + medio.y * 0.9 + grana * 0.5) * (1 - IN.uv_MainTex.x));
            float h = IN.worldPos.y;
            float3 a1 = tex2Dbias(_Arenile, float4(w * 0.222, 0, s_lontano)).rgb - 0.5;
            float3 a2 = tex2Dbias(_Arenile, float4(float2(w.x * 0.8 - w.y * 0.6, w.x * 0.6 + w.y * 0.8) * 0.137, 0, s_lontano)).rgb - 0.5;
            float onda = h + medio.x * 0.16 + ampio.y * 0.10 + fine * 0.05;                              // la quota, con l'orlo mosso
            float bagnata = 1 - smoothstep(-0.44, -0.24, onda);
            float fondo = smoothstep(-0.62, -1.0, h);
            // Ionio: sabbia quasi bianca; Adriatico: più dorata
            float adriatico = smoothstep(-1500, 1500, w.x - 5800 + (w.y + 16000) * 0.12);
            fixed3 s = lerp(fixed3(0.90, 0.83, 0.69), fixed3(0.87, 0.76, 0.57), adriatico);
            float calpestata = smoothstep(0.30, 0.62, chiazze + fine * 0.4) * (1 - bagnata);      // qui orme, là increspature del vento
            s *= 1 + a1.r * 0.16 + lerp(a2.b * 0.16, a1.g * 0.42 + a2.g * 0.22, calpestata) * (1 - bagnata * 0.8) * (1 - fondo);
            s *= 0.97 + (largo - 0.5) * 0.10 + (chiazze - 0.5) * 0.08;
            s *= lerp(fixed3(1, 1, 1), fixed3(0.72, 0.66, 0.58), bagnata * (1 - fondo * 0.75));
            // il segno dell'ultima onda alta: conchiglie, legnetti, e a tratti i banchi bruni di posidonia secca
            float segno = 1 - smoothstep(0.0, 0.07, abs(onda + 0.17 + (ampio.x + medio.y) * 0.08));
            s = lerp(s, lerp(fixed3(0.38, 0.29, 0.19), fixed3(0.96, 0.94, 0.88), step(0.12, a1.r)), segno * smoothstep(0.10, 0.22, abs(a1.r)) * 0.8);
            float banco = smoothstep(0.55, 0.70, largo * 0.6 + chiazze * 0.4 + medio.x * 0.5 + fine * 0.30) * smoothstep(0.19, 0.04, abs(onda + 0.36 + grana * 0.12 + medio.y * 0.22));
            s = lerp(s, fixed3(0.27, 0.20, 0.13) * (1 + a1.r * 1.3 + a2.g * 0.8), banco * 0.92);
            // sul fondale: righe di sabbia e, più al largo, le praterie di posidonia
            // (dove la sabbia arriva al fondale piatto le due cose devono avere lo stesso colore)
            float laggiu = smoothstep(-2.35, -2.95, h);
            s *= 1 + a2.b * 0.16 * fondo * (1 - laggiu) * smoothstep(0.35, 0.6, chiazze + medio.y * 0.4);
            s = lerp(s, fixed3(0.784, 0.745, 0.588), laggiu);
            float prateria = (1 - laggiu) * smoothstep(-1.35, -1.9, h + medio.x * 0.5) * smoothstep(0.50, 0.60, tex2D(_Rumore, w * 0.00021 + 0.31).g + medio.x * 0.35 + fine * 0.15);
            s = lerp(s, fixed3(0.17, 0.22, 0.13) * (1 + a1.r), prateria * 0.9);
            // la duna: ciuffi d'erba e cuscini bassi sulla sabbia
            float ciuffi = IN.uv_MainTex.y * smoothstep(0.44, 0.66, chiazze * 0.35 + (fine + 0.5) * 0.65 + grana * 0.10 + (IN.uv_MainTex.y - 0.6) * 0.20);
            s = lerp(s, lerp(erbaTex * fixed3(1.25, 1.14, 1.05), fixed3(0.60, 0.56, 0.40), 0.35) + a1.r * 0.10, ciuffi * 0.75);
            c = lerp(c, s, liscio);
            #endif
            // terrapieni: al piede il terreno di intorno, poi erba secca con chiazze verdi
            float su = saturate((IN.uv_MainTex.x + fine * 1.2 + medio.y - 0.35) * 1.6) * _Scarpata;
            c = lerp(c, lerp(sparsa(_Incolto, uv * 1.7, misto), erbaTex * fixed3(0.88, 0.78, 0.8), smoothstep(0.45, 0.8, chiazze + fine * 0.5) * 0.7), su);
            c *= lerp(lerp(0.74, 1.16, largo) * lerp(0.86, 1.1, chiazze) * (1 + grana * 0.12), 1, liscio);
            // finto rilievo: le facce del terreno sono piane (25 m), qui il rumore fa da gobbe e solchi di qualche
            // metro, chiari verso il sole e scuri dall'altra parte, qua forti e là quasi niente (uguali dappertutto erano una pelle
            // di leopardo). Solo colore: collisioni e strade non cambiano.
            float2 ruv = w * 0.0026;
            float gx = tex2D(_Rumore, ruv + float2(0.0078, 0)).r - 0.5 - fine;
            float gz = tex2D(_Rumore, ruv + float2(0, 0.0078)).r - 0.5 - fine;
            float3 sole = normalize(_WorldSpaceLightPos0.xyz);
            c *= 1 - ((gx * sole.x + gz * sole.z) * 0.34 * smoothstep(0.2, 0.8, medio.x + 0.5) + medio.y * 0.12) * (1 - riva) * (1 - liscio * 0.8);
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
