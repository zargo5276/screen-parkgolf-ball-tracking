using UnityEngine;

public class BallStateReceiver : MonoBehaviour
{
    public int ballState;

    public void SetBallState(int state)
    {
        ballState = state;
        Debug.Log("📥 BallState 업데이트됨: " + ballState);
    }

    public int GetBallState()
    {
        return ballState;
    }
}
