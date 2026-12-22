// Veicoli visti da lontano (Core/AutoLontana.cs): un pezzo solo, senza texture. Il colore sta nei vertici e la loro
// trasparenza dice di che cosa si tratta (Tools/veicoli_lontani.py): 1 vernice, 0,75 vetro, 0,5 fanale rosso, 0,25 altre luci, 0 resto.
// Riflessi e luci sono gli stessi che Looks.PolishVehicle dà all'auto intera, così il cambio non si nota.
Shader "Salento/VeicoloLontano"
{
    Properties
    {
        _Color ("Vernice", Color) = (1,1,1,1)
        _Stop ("Luci di stop", Range(0,1)) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 150

        CGPROGRAM
        #pragma surface surf Standard nolightmap nodynlightmap nodirlightmap
        #pragma target 3.0

        struct Input { fixed4 color : COLOR; };

        UNITY_INSTANCING_BUFFER_START(Props)
            UNITY_DEFINE_INSTANCED_PROP(fixed4, _Color)
            UNITY_DEFINE_INSTANCED_PROP(half, _Stop)
        UNITY_INSTANCING_BUFFER_END(Props)

        void surf (Input IN, inout SurfaceOutputStandard o)
        {
            half k = IN.color.a;
            half vernice = step(0.875, k);
            half vetro = step(0.625, k) * (1 - vernice);
            half rosso = step(0.375, k) * (1 - vernice) * (1 - vetro);
            half luce = step(0.125, k) * (1 - vernice) * (1 - vetro) * (1 - rosso);
            half stop = rosso * UNITY_ACCESS_INSTANCED_PROP(Props, _Stop);

            half3 c = IN.color.rgb;
            c = lerp(c, c * UNITY_ACCESS_INSTANCED_PROP(Props, _Color).rgb, vernice);
            o.Albedo = lerp(c, half3(1.0, 0.14, 0.08), stop);
            o.Emission = rosso * lerp(half3(0.18, 0.02, 0.01), half3(1.4, 0.12, 0.05), stop) + luce * half3(0.35, 0.32, 0.22);
            o.Metallic = vernice * 0.28 + vetro * 0.16;
            o.Smoothness = 0.2 + vernice * 0.52 + vetro * 0.7;
        }
        ENDCG
    }
    FallBack "Diffuse"
}
