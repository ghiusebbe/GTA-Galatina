// Shader leggero per case, strade e arredi (al posto dello Standard di Unity, pesante sui telefoni):
// diffuso semplice stile PS2 (niente riflessi), ombre del sole, nebbia, rilievo opzionale.
// Di notte somma la luce dei lampioni letta dalla "mappa di luce" vista dall'alto che disegna Lampioni.cs:
// ogni cella sa qual è il lampione più vicino (R = c'è, G = quota della lanterna, BA = dove sta rispetto alla cella),
// e qui si calcola la luce come una lampada vera: distanza e superficie girata verso la lanterna (muri compresi).
Shader "Salento/Mondo"
{
    Properties
    {
        _Color ("Colore", Color) = (1, 1, 1, 1)
        _MainTex ("Texture", 2D) = "white" {}
        [Normal] _BumpMap ("Rilievo", 2D) = "bump" {}
        _BumpScale ("Forza rilievo", Float) = 1
        _EmissionColor ("Emissione", Color) = (0, 0, 0, 1)
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 200

        CGPROGRAM
        #pragma surface surf Lambert fullforwardshadows
        // non shader_feature: i materiali nascono dal codice, e nel gioco costruito Unity scarterebbe il rilievo
        #pragma multi_compile_local _ _NORMALMAP
        #pragma target 3.0

        sampler2D _MainTex;
        sampler2D _BumpMap;
        float _BumpScale;
        fixed4 _Color;
        fixed4 _EmissionColor;

        sampler2D _SalentoLuce;       // mappa di luce dei lampioni (vista dall'alto)
        float4 _SalentoLuceRect;      // xy = angolo in basso (x, z), zw = 1 / lato in metri
        float4 _SalentoLuceTerra;     // x = quota base, y = escursione (G 0..1 -> quota), z = raggio della luce, w = celle per lato
        float4 _SalentoLuceColore;    // colore e forza della luce al sodio
        float _SalentoLampade;        // 0 giorno .. 1 notte

        struct Input { float2 uv_MainTex; float3 worldPos; float3 worldNormal; INTERNAL_DATA };

        void surf (Input IN, inout SurfaceOutput o)
        {
            fixed4 c = tex2D(_MainTex, IN.uv_MainTex) * _Color;
            o.Albedo = c.rgb;
            o.Alpha = c.a;
            #if _NORMALMAP
            o.Normal = UnpackScaleNormal(tex2D(_BumpMap, IN.uv_MainTex), _BumpScale);
            #endif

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
