// Immagini con parti trasparenti attaccate alle cose: insegne dei negozi, insegne a bandiera, stemmi delle auto.
// Fa quello che fa "Unlit/Transparent" di Unity, che però nell'eseguibile non c'è: il codice lo cercava per nome, non lo
// trovava e ripiegava su uno shader senza trasparenza, col nero al posto del trasparente. Questo sta in Resources: c'è sempre.
Shader "Salento/Insegna"
{
    Properties { _MainTex ("Immagine", 2D) = "white" {} }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Cull Back ZWrite Off Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; UNITY_FOG_COORDS(1) };
            v2f vert (appdata_base v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = v.texcoord.xy;
                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }
            fixed4 frag (v2f i) : SV_Target
            {
                fixed4 c = tex2D(_MainTex, i.uv);
                UNITY_APPLY_FOG(i.fogCoord, c);
                return c;
            }
            ENDCG
        }
    }
}
