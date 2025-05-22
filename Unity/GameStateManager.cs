using UnityEngine;

public enum GameState { Ready, Shot1, Shot2 }

// 현재 상태 저장, UIManager에 전달
public class GameStateManager : MonoBehaviour
{
    public static GameStateManager Instance;
    public GameState CurrentState { get; private set; } = GameState.Ready;

    private void Awake()
    {
        if (Instance == null) Instance = this;
        else Destroy(gameObject);
    }

    public void SetState(GameState state) // 게임 상태 설정 및 UI 반영
    {
        CurrentState = state;
        UIManager.Instance?.ShowStateText(state.ToString()); 
    }

}
