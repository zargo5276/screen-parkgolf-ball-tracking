using UnityEngine;

public enum GameState { None, Ready, Shot } // ← 초기값을 None으로 설정

public class GameStateManager : MonoBehaviour
{
    public static GameStateManager Instance;
    public GameState CurrentState { get; private set; } = GameState.None;

    private void Awake()
    {
        if (Instance == null) Instance = this;
        else Destroy(gameObject);
    }

    public void SetState(GameState state)
    {
        CurrentState = state;
        UIManager.Instance?.ShowStateText(state.ToString()); 
    }

}
