using UnityEngine;
using UnityEngine.SceneManagement;
using System.Collections;

// 게임의 흐름을 제어, 공과 홀을 관리
public class BallManager : MonoBehaviour
{
    public GameObject[] balls; // Ball_Hole1 ~ 5
    public GameObject[] flags; // Flag_Hole1 ~ 5
    public FollowCamera followCamera; 
    public Vector3[] cameraOffsets;   // 홀별 카메라 오프셋 설정
    public MiniMapTracker miniMapTracker;

    private Transform[] startPoints;
    private int currentHole = 0;

    private BallStateReceiver stateReceiver;
    private BallVelocityReceiver velocityReceiver;

    private string lastState = "";
    private bool isShotProcessing = false;

    // 각 홀의 시작 위치 저장
    void Awake()
    {
        startPoints = new Transform[balls.Length];
        for (int i = 0; i < balls.Length; i++)
        {
            GameObject sp = new GameObject("StartPoint_Hole" + (i + 1));
            sp.transform.position = balls[i].transform.position;
            sp.transform.rotation = balls[i].transform.rotation;
            startPoints[i] = sp.transform;
        }
    }

    void Start()
    {
        MoveBallToStart();
        StartCoroutine(CheckBallStateRoutine()); // 상태 확인 루틴 시작
    }

    // 0.2초마다 공의 상태 확인하여 타격 처리
    IEnumerator CheckBallStateRoutine()
    {
        while (true)
        {
            yield return new WaitForSeconds(0.2f);

            if (stateReceiver == null)
                stateReceiver = GetCurrentBall().GetComponent<BallStateReceiver>();

            if (velocityReceiver == null)
                velocityReceiver = GetCurrentBall().GetComponent<BallVelocityReceiver>();

            if (stateReceiver != null && stateReceiver.ReadBallStatus())
            {
                string state = stateReceiver.currentState.Trim();

                // 공이 정지 상태
                if (state == "0" && lastState != "0")
                {
                    GameStateManager.Instance.SetState(GameState.Ready);
                    lastState = "0";
                    isShotProcessing = false;
                }
                // 공이 타격 상태
                else if (state == "1" && !isShotProcessing)
                {
                    GameStateManager.Instance.SetState(GameState.Shot1);
                    velocityReceiver?.ApplySpeedFromFile();

                    isShotProcessing = true;
                    lastState = "1";
                }
            }
        }
    }

    // 현재 홀의 공을 시작 위치로 이동
    public void MoveBallToStart()
    {
        for (int i = 0; i < balls.Length; i++)
        {
            balls[i].SetActive(i == currentHole); // 현재 홀 공만 활성화

            // 디버그용 타격 초기화
            var hitter = balls[i].GetComponent<BallDebugHitter>();
            if (hitter != null)
            {
                hitter.ResetHit();
                hitter.flag = flags[i].transform;
            }

            if (i == currentHole)
            {
                balls[i].transform.position = startPoints[i].position;
                balls[i].transform.rotation = startPoints[i].rotation;

                if (followCamera != null)
                {
                    followCamera.SetTarget(balls[i].transform, flags[i].transform);

                    // 현재 홀의 카메라 오프셋 설정
                    if (cameraOffsets != null && i < cameraOffsets.Length)
                    {
                        followCamera.SetOffset(cameraOffsets[i]);
                    }
                }

                stateReceiver = balls[i].GetComponent<BallStateReceiver>();
                velocityReceiver = balls[i].GetComponent<BallVelocityReceiver>();
            }
        }

        if (miniMapTracker != null)
        {
            miniMapTracker.ballTarget = balls[currentHole].transform;
            miniMapTracker.flagTarget = flags[currentHole].transform;
        }
    }

    // 현재 홀의 공에 속도 적용
    public void ApplyBallSpeed()
    {
        GameObject currentBall = GetCurrentBall();
        BallVelocityReceiver receiver = currentBall.GetComponent<BallVelocityReceiver>();
        if (receiver != null)
        {
            receiver.ApplySpeedFromFile();
        }
    }
    
    // 다음 홀로 이동
    public void NextHole()
    {
        currentHole++;
        if (currentHole < balls.Length)
        {
            MoveBallToStart();
            GameStateManager.Instance.SetState(GameState.Ready);
            lastState = "0";
            isShotProcessing = false;
        }
        else
        {
            Debug.Log("게임 종료! 메인 씬으로 이동합니다.");
            SceneManager.LoadScene("MainScene");
        }
    }

    public GameObject GetCurrentBall()
    {
        return balls[currentHole];
    }

    public int GetCurrentHoleIndex()
    {
        return currentHole;
    }
}
