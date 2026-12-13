// Case viste da lontano: un pezzo solo per riquadro di paese, senza texture. Il colore sta nei vertici
// (la tinta media di ogni muro), così bastano un materiale e un disegno al posto di decine (vedi MeshBatcher.Lontano).
Shader "Salento/Lontano"
{
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 100

        CGPROGRAM
        #pragma surface surf Lambert noshadow

        struct Input { fixed4 color : COLOR; };

        void surf (Input IN, inout SurfaceOutput o)
        {
            o.Albedo = IN.color.rgb;
        }
        ENDCG
    }
    FallBack "Legacy Shaders/VertexLit"
}
