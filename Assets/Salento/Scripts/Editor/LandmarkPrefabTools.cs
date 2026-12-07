using System.IO;
using UnityEditor;
using UnityEngine;

namespace Salento.EditorTools
{
    public static class LandmarkPrefabTools
    {
        const string Models = "Assets/Salento/Modelli";
        const string Landmarks = "Assets/Salento/Resources/Salento/Landmarks";

        /// <summary>
        /// Per ogni modello in Assets/Salento/Modelli crea (o aggiorna) il prefab con lo stesso nome in
        /// Resources/Salento/Landmarks: il nome è l'id del luogo in world.json.
        /// Gli FBX esportati da Tools/blender_landmark.py contengono [id]_LOD0 e [id]_LOD1 (Unity ne fa un LODGroup)
        /// e [id]_collider, una mesh semplice che qui diventa il MeshCollider e non viene disegnata.
        /// </summary>
        [MenuItem("Salento/Crea prefab dei monumenti dai modelli")]
        public static void BuildPrefabs()
        {
            Directory.CreateDirectory(Landmarks);
            int count = 0;
            foreach (string guid in AssetDatabase.FindAssets("t:Model", new[] { Models }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(path));

                // Gli FBX esportati da Tools/blender_landmark.py (axis_forward="Z") hanno i vertici già
                // allineati agli assi di Unity (X=est, Y=alto, Z=nord) ma una rotazione nodo di 180° su Y.
                foreach (Transform child in go.transform)
                    if (Mathf.Abs(Mathf.DeltaAngle(child.localEulerAngles.y, 180f)) < 1f)
                        child.localRotation = Quaternion.identity;

                bool hasCollider = false;
                foreach (var mf in go.GetComponentsInChildren<MeshFilter>())
                {
                    if (!mf.name.EndsWith("_collider")) continue;
                    mf.gameObject.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh;
                    mf.GetComponent<MeshRenderer>().enabled = false;
                    hasCollider = true;
                }
                if (!hasCollider)   // modello fatto a mano, senza mesh di collisione: collisione su tutto
                    foreach (var mf in go.GetComponentsInChildren<MeshFilter>())
                        mf.gameObject.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh;

                // dettaglio pieno da vicino, versione leggera da lontano, niente oltre
                var lodGroup = go.GetComponent<LODGroup>();
                if (lodGroup != null)
                {
                    var lods = lodGroup.GetLODs();
                    if (lods.Length == 2)
                    {
                        lods[0].screenRelativeTransitionHeight = 0.3f;
                        lods[1].screenRelativeTransitionHeight = 0.01f;
                        lodGroup.SetLODs(lods);
                    }
                }

                string name = Path.GetFileNameWithoutExtension(path);
                string legacyFbx = Landmarks + "/" + name + ".fbx";
                if (File.Exists(legacyFbx))
                    AssetDatabase.DeleteAsset(legacyFbx);
                PrefabUtility.SaveAsPrefabAsset(go, Landmarks + "/" + name + ".prefab");
                Object.DestroyImmediate(go);
                count++;
            }
            AssetDatabase.Refresh();
            Debug.Log($"[Salento] {count} prefab creati in {Landmarks}");
        }
    }
}
