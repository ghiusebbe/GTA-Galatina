// Colori del cielo, decisi da World/Cielo.cs secondo l'ora e il meteo. Li usano il cielo (Cielo.shader) e il mare
// che lo riflette (Mare.shader): si cambiano qui e restano uguali sopra e sotto.
#ifndef SALENTO_CIELO
#define SALENTO_CIELO

float4 _CieloAlto;       // colore allo zenit; w = stelle
float4 _CieloMezzo;      // colore a mezza altezza
float4 _CieloBasso;      // colore all'orizzonte (= nebbia); w = 1 quando il cielo è acceso
float4 _CieloBagliore;   // alone attorno al sole; w = forza
float4 _CieloLuce;       // parti illuminate delle nuvole; w = quante nuvole di bel tempo
float4 _CieloOmbra;      // parti in ombra; w = quanta coltre (0 niente, 1 cielo chiuso)
float4 _CieloSole;       // verso il sole; w = quanto si vede il disco
float4 _CieloLuna;       // verso la luna; w = quanto si vede
float4 _CieloVento;      // x giro delle nuvole, yz scorrimento di veli e coltre, w quantità di veli

// h = altezza della direzione (0 orizzonte, 1 zenit)
float3 cieloSfumatura (float h)
{
    float3 c = lerp(_CieloMezzo.rgb, _CieloAlto.rgb, smoothstep(0.15, 0.80, h));
    return lerp(_CieloBasso.rgb, c, smoothstep(0.03, 0.36, h));
}

// alone largo del sole: al tramonto accende tutto un lato del cielo. verso = coseno dell'angolo col sole
float3 cieloAlone (float3 c, float verso)
{
    return c + _CieloBagliore.rgb * _CieloBagliore.w * (pow(verso, 5.0) * 0.35 + pow(verso, 40.0) * 0.40) * (1.0 - c * 0.6);
}

// il disco: bianco quando è alto, dorato quando è basso
float3 cieloOro ()
{
    return lerp(float3(1.0, 0.92, 0.66), float3(1.0, 1.0, 0.97), smoothstep(0.10, 0.40, _CieloSole.y));
}

#endif
