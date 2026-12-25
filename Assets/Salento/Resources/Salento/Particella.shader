// Particelle di fumo, fuoco, scintille e lampi (Core/Effetti.cs). Texture da Tools/genera_effetti.py.
// Il colore di ogni particella arriva dal particellare (colore del vertice): lo stesso fumo può essere bianco,
// grigio o nero. Due modi, scelti dal materiale:
//   _Additivo = 0  fusione normale (fumo, palla di fuoco): RGBA della texture per il colore del vertice
//   _Additivo = 1  luce che si somma (fiamme, scintille, lampi): RGB per colore e alfa del vertice, su nero
// La nebbia della scena vale anche qui; sulle parti additive sfuma verso il nero, sennò brillerebbero nella foschia.
// _Nebbia = 0 la toglie: i fuochi d'artificio, a 300 m di notte, sparirebbero.
Shader "Salento/Particella"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        [Enum(UnityEngine.Rendering.BlendMode)] _Src ("Fusione sorgente", Float) = 5      // SrcAlpha
        [Enum(UnityEngine.Rendering.BlendMode)] _Dst ("Fusione destinazione", Float) = 10 // OneMinusSrcAlpha
        _Additivo ("Additivo", Float) = 0
        _Nebbia ("Nebbia", Range(0, 1)) = 1
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" "PreviewType" = "Plane" }
        Blend [_Src] [_Dst]
        ZWrite Off
        Cull Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "UnityCG.cginc"

            sampler2D _MainTex;
            float4 _MainTex_ST;
            float _Additivo, _Nebbia;

            struct appdata { float4 vertex : POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; UNITY_FOG_COORDS(1) };

            v2f vert (appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = TRANSFORM_TEX(v.uv, _MainTex);
                o.color = v.color;
                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                fixed4 t = tex2D(_MainTex, i.uv);
                fixed4 col;
                if (_Additivo > 0.5)
                {
                    col = fixed4(t.rgb * i.color.rgb * i.color.a, 1);
                    fixed4 limpido = col;
                    UNITY_APPLY_FOG_COLOR(i.fogCoord, col, fixed4(0, 0, 0, 0));
                    col = lerp(limpido, col, _Nebbia);
                }
                else
                {
                    col = t * i.color;
                    UNITY_APPLY_FOG(i.fogCoord, col);
                }
                return col;
            }
            ENDCG
        }
    }
}
