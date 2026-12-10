// Shader leggero per case, strade e arredi (al posto dello Standard di Unity, pesante sui telefoni):
// diffuso semplice stile PS2 (niente riflessi), ombre del sole, nebbia, rilievo opzionale.
// Di notte somma la luce dei lampioni letta dalla "mappa di luce" vista dall'alto che disegna Lampioni.cs:
// R = quanta luce arriva in quel punto, G = altezza del selciato sotto il lampione (la luce sfuma salendo sui muri).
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
        #pragma shader_feature_local _NORMALMAP
        #pragma target 3.0

        sampler2D _MainTex;
        sampler2D _BumpMap;
        float _BumpScale;
        fixed4 _Color;
        fixed4 _EmissionColor;

        sampler2D _SalentoLuce;       // mappa di luce dei lampioni (vista dall'alto)
        float4 _SalentoLuceRect;      // xy = angolo in basso (x, z), zw = 1 / lato in metri
        float4 _SalentoLuceTerra;     // x = quota base, y = escursione (G 0..1 -> quota)
        float4 _SalentoLuceColore;    // colore e forza della luce al sodio
        float _SalentoLampade;        // 0 giorno .. 1 notte

        struct Input { float2 uv_MainTex; float3 worldPos; };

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
                float suolo = _SalentoLuceTerra.x + L.g * _SalentoLuceTerra.y;
                float h = IN.worldPos.y - suolo;
                luce = L.r * saturate(1 - h / 6.5) * saturate(h + 1.5) * dentro * _SalentoLampade;
            }
            o.Emission = o.Albedo * _SalentoLuceColore.rgb * luce + _EmissionColor.rgb;
        }

        ENDCG
    }
    FallBack "Legacy Shaders/Diffuse"
}
