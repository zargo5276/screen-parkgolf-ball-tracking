using UnityEngine;
using UnityEngine.SceneManagement;

public class SceneReturnManager : MonoBehaviour
{
    void Update()
    {
        if (Input.GetKeyDown(KeyCode.Q))
        {
            Debug.Log("🔙 Q키 입력 → MainScene으로 복귀");
            SceneManager.LoadScene("MainScene");
        }
    }
}
