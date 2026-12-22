// Non disegna niente. Serve per far sparire una parte di un pezzo (le targhe dipinte sui paraurti dei modelli più vecchi,
// vedi Core/Targhe.cs): Unity salta i passaggi con un LightMode che non conosce, quindi non costa e non fa ombra.
Shader "Salento/Nascosto"
{
    SubShader
    {
        Tags { "RenderType" = "Nascosto" "Queue" = "Geometry" "IgnoreProjector" = "True" }
        Pass
        {
            Tags { "LightMode" = "Nascosto" }
            ColorMask 0
            ZWrite Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            float4 vert (float4 v : POSITION) : SV_POSITION { return UnityObjectToClipPos(v); }
            fixed4 frag () : SV_Target { return 0; }
            ENDCG
        }
    }
}
